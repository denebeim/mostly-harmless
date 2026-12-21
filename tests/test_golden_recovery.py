"""Failure-path regressions for image review findings; no live VM operations."""
import base64
import copy
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import jinja2
import yaml

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import golden_images as images
import golden_accept as accept
import golden_proxmox as proxmox
import golden_refresh as refresh
import golden_releases as releases


class RecoveryTests(unittest.TestCase):
    def test_ssh_destination_and_command_cannot_add_shell_syntax(self):
        with self.assertRaisesRegex(ValueError,"hostname"):
            accept.ssh_command({"host":"host; touch /tmp/injected"})
        with self.assertRaises(ValueError):
            accept.prepare_ssh({}, {},81200,"192.168.42.2;true",Path("key"),Path("/tmp"))
        import shlex
        command="echo '$HOME'; touch /tmp/not-executed"
        accept.SSH_SESSIONS[81200]=["ssh","ansible@192.168.42.200"]
        try:
            with mock.patch.object(accept.subprocess,"run",return_value=subprocess.CompletedProcess([],0,"", "")) as run:
                accept.execute({}, {"key":"debian-13"},81200,command)
            self.assertFalse(run.call_args.kwargs["shell"])
            self.assertEqual(shlex.split(run.call_args.args[0][-1]),["sudo","-n","/bin/bash","-lc",command])
        finally:
            accept.SSH_SESSIONS.pop(81200)

    def test_candidate_creation_response_loss_reuses_only_same_owned_artifact(self):
        cfg={"template":"1","description":json.dumps({"owner":proxmox.MARKER,"kind":"template","key":"debian-13","sha256":"same"})}
        data=dict(action="template",vmid=201200,key="debian-13",resume_candidate=True,sha256="same")
        with mock.patch.object(proxmox,"config",return_value=cfg),mock.patch.object(proxmox,"call") as call,mock.patch.object(proxmox,"bootstrap_access",return_value=("/keys",None,["fingerprint"])):
            self.assertEqual(proxmox.main(data)["status"],"existing")
            call.assert_not_called()
            with self.assertRaises(ValueError):proxmox.main({**data,"sha256":"different"})
            with self.assertRaises(ValueError):proxmox.main({**data,"vmid":1200})

    def test_batch_resume_does_not_skip_unvisited_published_generation(self):
        with tempfile.TemporaryDirectory() as tmp:
            state=Path(tmp);directory=state/"next";directory.mkdir()
            path=directory/"manifest.json";path.write_text(json.dumps({"status":"published"}))
            progress=dict(started=["first"],accepted=["first"])
            entries=[{"key":"first"},{"key":"next"}]
            with mock.patch.object(refresh,"refresh") as stage,mock.patch.object(refresh,"publish"):
                refresh.refresh_set(entries,{},state,True,progress=progress)
            self.assertEqual(stage.call_count,1)
            self.assertEqual(stage.call_args.args[0],entries[1])
            self.assertFalse(stage.call_args.args[3])
            self.assertEqual(json.loads(path.read_text())["status"],"refresh-requested")
            self.assertEqual(json.loads((state/"refresh-run.json").read_text())["accepted"],["first","next"])

    def test_saved_run_resume_does_not_repeat_network_discovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            state=Path(tmp);catalog=state/"catalog.json"
            catalog.write_text(json.dumps({"images":[]}))
            saved={"images":[{"key":"new","template_id":1201,"active":True}]}
            (state/"refresh-run.json").write_text(json.dumps(dict(catalog=saved,keys=["new"],started=[],accepted=[])))
            argv=["refresh","--state",str(state),"--catalog",str(catalog),"--resume","--discover"]
            with mock.patch.object(sys,"argv",argv),mock.patch.object(refresh,"discover",side_effect=AssertionError("unexpected network discovery")),mock.patch.object(refresh,"refresh_set") as run:
                refresh.main()
            self.assertEqual(run.call_args.args[0],saved["images"])

    def test_download_and_metadata_enforce_https_redirects(self):
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/"image"
            def download(*args,**kwargs):
                Path(args[args.index("--output")+1]).write_text("downloaded")
            with mock.patch.object(images,"run",side_effect=download) as run:
                images.download("https://example.org/image",target)
            commands=[run.call_args.args]
            with mock.patch.object(releases.subprocess,"run",return_value=subprocess.CompletedProcess([],0,"metadata")) as run:
                self.assertEqual(releases.text("https://example.org/releases"),"metadata")
            commands.append(run.call_args.args[0])
            for command in commands:
                self.assertEqual(command[command.index("--proto")+1],"=https")
                self.assertEqual(command[command.index("--proto-redir")+1],"=https")

    def test_worker_key_rejects_newlines_options_and_extra_keys(self):
        plays=yaml.safe_load((ROOT/"golden_images.yaml").read_text())
        tasks=plays[-1]["tasks"]
        guard=next(t for t in tasks if "ansible.builtin.assert" in t)
        expressions=guard["ansible.builtin.assert"]["that"]
        env=jinja2.Environment()
        env.tests["match"]=lambda value,pattern: bool(re.match(pattern,value))
        def valid(key):
            return all(env.compile_expression(expression)(worker_key=key.strip()) for expression in expressions)
        self.assertTrue(valid("ssh-ed25519 AAAA deepthot-imagebuilder\n"))
        for key in ["ssh-ed25519 AAAA\nssh-ed25519 BBBB", "ssh-ed25519 AAAA\rcommand=x", 'command="bash" ssh-ed25519 AAAA', "ssh-rsa AAAA"]:
            self.assertFalse(valid(key),repr(key))
        self.assertLess(tasks.index(guard),next(i for i,t in enumerate(tasks) if "ansible.builtin.lineinfile" in t))

    def test_keyring_check_precedes_timer_configuration(self):
        tasks=yaml.safe_load((ROOT/"roles/golden_images/tasks/main.yaml").read_text())
        check=next(i for i,t in enumerate(tasks) if t.get("register")=="golden_ubuntu_keyring")
        require=next(i for i,t in enumerate(tasks) if "signing keyring before" in t["name"])
        timer=next(i for i,t in enumerate(tasks) if "ansible.builtin.systemd" in t)
        self.assertLess(check,require)
        self.assertLess(require,timer)
        assertions=tasks[require]["ansible.builtin.assert"]["that"]
        env=jinja2.Environment()
        for stat in [{"exists":False},{"exists":True,"isreg":False,"size":4},{"exists":True,"isreg":True,"size":0}]:
            self.assertFalse(all(env.compile_expression(x)(golden_ubuntu_keyring={"stat":stat}) for x in assertions))

    def test_publisher_timeout_names_operation(self):
        with mock.patch.object(accept,"ssh_command",return_value=["ssh","host"]):
            with mock.patch.object(accept.subprocess,"run",side_effect=subprocess.TimeoutExpired("ssh",60)) as run:
                with self.assertRaisesRegex(TimeoutError,"ready.*debian-13.*81200"):
                    accept.remote({},dict(action="ready",key="debian-13",vmid=81200))
                self.assertEqual(run.call_args.kwargs["timeout"],60)

    def test_existing_candidate_is_verified_without_creation(self):
        with tempfile.TemporaryDirectory() as tmp:
            state=Path(tmp);directory=state/"debian-13";directory.mkdir()
            manifest={"candidate_template_id":201200,"prepared_sha256":"checksum","template":{"vmid":201200}}
            (directory/"manifest.json").write_text(json.dumps(manifest))
            with mock.patch.object(accept,"digest",return_value="checksum"),mock.patch.object(accept,"upload") as upload,mock.patch.object(accept,"remote",return_value={"status":"candidate-matches"}) as remote:
                self.assertEqual(accept.template({"key":"debian-13"},{},state,True),{"vmid":201200})
            upload.assert_not_called()
            self.assertEqual(remote.call_args.args[1]["action"],"check-candidate")

    def test_later_acceptance_failure_never_promotes_earlier_image(self):
        entries=[{"key":"first"},{"key":"second"}]
        with mock.patch.object(refresh,"refresh",side_effect=[None,RuntimeError("failed test")]),mock.patch.object(refresh,"publish") as publish:
            with self.assertRaisesRegex(RuntimeError,"failed test"):
                refresh.refresh_set(entries,{},Path("/unused"))
            publish.assert_not_called()
        events=[]
        with mock.patch.object(refresh,"refresh",side_effect=lambda image,*a,**k:events.append("test "+image["key"])),mock.patch.object(refresh,"publish",side_effect=lambda image,*a:events.append("publish "+image["key"])):
            refresh.refresh_set(entries,{},Path("/unused"))
        self.assertEqual(events,["test first","test second","publish first","publish second"])

    def test_discovery_resume_uses_saved_proposal_and_retains_it_on_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            state=Path(tmp)
            catalog=state/"catalog.json";catalog.write_text(json.dumps({"images":[]}))
            proposal={"images":[{"key":"new","template_id":1201,"active":True}]}
            path=state/"proposed-catalog.json";path.write_text(json.dumps(proposal))
            argv=["golden_refresh","--state",str(state),"--catalog",str(catalog),"--resume","--discover"]
            with mock.patch.object(sys,"argv",argv),mock.patch.object(refresh,"discover") as discover,mock.patch.object(refresh,"refresh_set",side_effect=RuntimeError("still failing")) as run:
                with self.assertRaises(RuntimeError):refresh.main()
                self.assertEqual(run.call_args.args[0],proposal["images"])
                discover.assert_not_called()
                self.assertTrue(path.exists())
                self.assertFalse((state/"release-catalog.json").exists())
            with mock.patch.object(sys,"argv",argv),mock.patch.object(refresh,"refresh_set"):
                refresh.main()
            self.assertFalse(path.exists())
            self.assertEqual(json.loads((state/"release-catalog.json").read_text()),proposal)

    def test_pending_updates_reject_before_acceptance_and_clean_test(self):
        with tempfile.TemporaryDirectory() as tmp:
            state=Path(tmp);directory=state/"debian-13";directory.mkdir()
            (state/"test_ed25519").write_text("private-test-only")
            (state/"test_ed25519.pub").write_text("ssh-ed25519 AAAA")
            manifest={"status":"template-awaiting-tests","candidate_template_id":201200,"prepared_virtual_size":2*1024**3,"upstream_virtual_size":3*1024**3}
            path=directory/"manifest.json";path.write_text(json.dumps(manifest))
            details=dict(hostname="golden-test-debian-13-a",agent_state="active",root_bytes=4*1024**3,machine_id="a"*32,root_uuid="root",fstab="UUID=root / ext4 defaults 0 1",ssh_host_key="ssh-ed25519 AAAA")
            def remote(catalog,data):
                return {"ready":True,"addresses":["192.168.42.200"]}
            with mock.patch.object(accept,"remote",side_effect=remote) as calls,mock.patch.object(accept,"prepare_ssh"),mock.patch.object(accept,"cloud_status",return_value={}),mock.patch.object(accept,"checked_exec",side_effect=[json.dumps(details),"inventory",json.dumps({"pending":["update"]})]),mock.patch.object(accept.subprocess,"run"):
                with self.assertRaisesRegex(RuntimeError,"pending package"):
                    accept.test({"key":"debian-13","template_id":1200,"family":"debian","memory_mib":512},{"storage":"heartogold"},state)
            actions=[call.args[1]["action"] for call in calls.call_args_list]
            self.assertNotIn("mark-accepted",actions)
            self.assertEqual(actions[-1],"delete")
            self.assertEqual(json.loads(path.read_text())["status"],"updates-pending")

    def test_pending_candidate_resume_rebuilds_instead_of_reaccepting(self):
        with tempfile.TemporaryDirectory() as tmp:
            state=Path(tmp);directory=state/"debian-13";directory.mkdir()
            path=directory/"manifest.json"
            path.write_text(json.dumps({"status":"updates-pending","candidate_template_id":201200}))
            with mock.patch.object(refresh,"remote") as remote,mock.patch.object(refresh,"fetch",side_effect=RuntimeError("rebuild reached")) as fetch,mock.patch.object(refresh,"test") as test:
                with self.assertRaisesRegex(RuntimeError,"rebuild reached"):
                    refresh.refresh({"key":"debian-13"},{},state,True)
            self.assertTrue(remote.call_args.args[1]["discard_failed"])
            fetch.assert_called_once();test.assert_not_called()
            self.assertNotIn("candidate_template_id",json.loads(path.read_text()))

    def test_failed_promotion_preserves_old_fallback_and_removes_new_disk(self):
        initial={"scsi0":"store:current,format=qcow2","unused0":"store:older","description":json.dumps({"previous_volume":"store:older"})}
        cfg=copy.deepcopy(initial);events=[]
        def call(*args,**kwargs):
            events.append(args)
            if args[:2]==("qm","set"):
                if "--scsi0" in args:
                    drive=args[args.index("--scsi0")+1]
                    if "import-from" in drive:
                        cfg["unused1"]="store:current";cfg["scsi0"]="store:new"
                    else:
                        cfg["scsi0"]=drive;cfg.pop("unused1",None);cfg["unused2"]="store:new"
                if "--description" in args:cfg["description"]=args[args.index("--description")+1]
            if args[:2]==("qm","template"):
                raise RuntimeError("template conversion failed")
            if args[:3]==("qm","disk","unlink"):
                cfg.pop(args[args.index("--idlist")+1])
        with mock.patch.object(proxmox,"config",side_effect=lambda vmid:copy.deepcopy(cfg)),mock.patch.object(proxmox,"call",side_effect=call):
            with self.assertRaisesRegex(RuntimeError,"template conversion failed"):
                proxmox.replace_disk(1200,{"storage":"store","path":"/image"},initial,{"sha256":"new"})
        self.assertEqual(cfg["scsi0"],initial["scsi0"])
        self.assertEqual(cfg["unused0"],"store:older")
        self.assertEqual(cfg["description"],initial["description"])
        self.assertNotIn("store:new",proxmox.volume_slots(cfg).values())
        removed=[args[args.index("--idlist")+1] for args in events if args[:3]==("qm","disk","unlink")]
        self.assertEqual(removed,["unused2"])

    def test_successful_promotion_retires_old_fallback_only_after_commit(self):
        initial={"scsi0":"store:current","description":json.dumps({"previous_volume":"store:older"})}
        events=[]
        with mock.patch.object(proxmox,"call",side_effect=lambda *args:events.append(args)),mock.patch.object(proxmox,"bootstrap_access",return_value=("/keys",None,None)),mock.patch.object(proxmox,"remove_unused",side_effect=lambda *args:events.append(("cleanup",*args))):
            proxmox.replace_disk(1200,{"storage":"store","path":"/image"},initial,{"sha256":"new"})
        commit=next(i for i,args in enumerate(events) if "--sshkeys" in args)
        cleanup=next(i for i,args in enumerate(events) if args[0]=="cleanup")
        self.assertGreater(cleanup,commit)
        self.assertEqual(events[cleanup][2],{"store:older"})

    def test_test_clone_receives_ownership_in_clone_command(self):
        source={"description":json.dumps({"owner":proxmox.MARKER,"kind":"template","key":"debian-13"})}
        def call(*args,**kwargs):
            if args[0]=="pvesh":return subprocess.CompletedProcess(args,0,"[]","")
            if args[:2]==("qm","clone"):raise RuntimeError("clone interrupted")
        memory=mock.Mock();memory.read_text.return_value="MemAvailable: 99999999 kB"
        data=dict(action="clone",key="debian-13",vmid=81200,template_id=201200,storage="store",name="test",memory_mib=512)
        with mock.patch.object(proxmox,"owner",return_value=source),mock.patch.object(proxmox,"config",return_value=None),mock.patch.object(proxmox,"Path",return_value=memory),mock.patch.object(proxmox,"call",side_effect=call) as calls:
            with self.assertRaisesRegex(RuntimeError,"clone interrupted"):proxmox.main(data)
        clone=calls.call_args.args
        description=json.loads(clone[clone.index("--description")+1])
        self.assertEqual(description,{"owner":proxmox.MARKER,"kind":"test","key":"debian-13"})


if __name__=="__main__":
    unittest.main()
