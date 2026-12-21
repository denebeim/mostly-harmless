"""Exercise the rendered socket policy on real disposable Unix-socket ACLs."""
import os
from pathlib import Path
import shlex
import shutil
import socket
import subprocess
import tempfile
import unittest

import yaml
from jinja2 import Environment

ROOT = Path(__file__).resolve().parents[1]
ROLE = ROOT / "roles/machines/docker"
TASKS = yaml.safe_load((ROLE / "tasks/socket_access.yaml").read_text())
TEMPLATE = (ROLE / "templates/ipa-socket-access.conf.j2").read_text()
ENV = Environment()
ENV.filters["bool"] = bool


@unittest.skipUnless(shutil.which("setfacl") and shutil.which("getfacl"), "ACL utilities required")
class DockerSocketAccessTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.path = str(Path(self.directory.name) / "docker.sock")
        self.listener = None
        self.create_socket()

    def tearDown(self):
        self.listener.close()
        self.directory.cleanup()

    def create_socket(self):
        if self.listener:
            self.listener.close()
            os.unlink(self.path)
        self.listener = socket.socket(socket.AF_UNIX)
        self.listener.bind(self.path)
        os.chmod(self.path, 0o660)

    def acl(self):
        return subprocess.check_output(
            ["getfacl", "--absolute-names", "--numeric", "--omit-header", self.path], text=True)

    def apply_unit(self, gid):
        rendered = ENV.from_string(TEMPLATE).render(docker_ipa_socket_gid=str(gid))
        line = next(line for line in rendered.splitlines() if line.startswith("ExecStartPost="))
        argv = shlex.split(line.split("=", 1)[1])
        self.assertEqual(argv[-1], "/run/docker.sock")
        subprocess.run(argv[:-1] + [self.path], check=True)

    def needs_grant(self):
        task = next(t for t in TASKS if t["name"].startswith("Grant the IPA group"))
        expression = task["when"][-1]
        content = self.acl()
        return ENV.compile_expression(expression)(
            docker_ipa_socket_gid="424242",
            docker_ipa_socket_acl={"stdout": content, "stdout_lines": content.splitlines()},
        )

    def test_grant_preserves_local_group_and_denies_everyone_else(self):
        self.apply_unit(424242)
        content = self.acl()
        self.assertIn("group:424242:rw-", content)
        self.assertIn("group::rw-", content)
        self.assertIn("other::---", content)
        self.assertFalse(self.needs_grant())

    def test_recreated_socket_needs_the_persisted_start_hook(self):
        self.apply_unit(424242)
        self.create_socket()
        self.assertNotIn("group:424242:", self.acl())
        self.assertTrue(self.needs_grant())
        self.apply_unit(424242)
        self.assertFalse(self.needs_grant())

    def test_restrictive_mask_is_repaired_instead_of_false_idempotence(self):
        self.apply_unit(424242)
        subprocess.run(["setfacl", "--modify", "m::r", self.path], check=True)
        self.assertTrue(self.needs_grant())
        self.apply_unit(424242)
        self.assertFalse(self.needs_grant())

    def test_removal_preserves_other_grants_and_local_service_access(self):
        self.apply_unit(424242)
        self.apply_unit(424243)
        task = next(t for t in TASKS if t["name"].startswith("Remove only superseded"))
        argv = [
            ENV.from_string(arg).render(item="424242") if isinstance(arg, str) else arg
            for arg in task["ansible.builtin.command"]["argv"]
        ]
        subprocess.run(argv[:-1] + [self.path], check=True)
        content = self.acl()
        self.assertNotIn("group:424242:", content)
        self.assertIn("group:424243:rw-", content)
        self.assertIn("group::rw-", content)
        self.assertIn("other::---", content)

    def test_enabled_only_on_enrolled_hosts_and_with_explicit_policy(self):
        expression = TASKS[0]["ansible.builtin.set_fact"]["docker_ipa_socket_enabled"][3:-3]
        evaluate = ENV.compile_expression(expression)
        self.assertTrue(evaluate(group_names=["tag_ipa"], docker_ipa_socket_access=True))
        self.assertFalse(evaluate(group_names=["tag_docker"], docker_ipa_socket_access=True))
        self.assertFalse(evaluate(group_names=["tag_ipa"], docker_ipa_socket_access=False))


if __name__ == "__main__":
    unittest.main()
