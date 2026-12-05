#!/usr/bin/env python3
"""Refresh active golden releases, testing candidates before publication."""
import argparse
import fcntl
import json
from pathlib import Path

from golden_images import ROOT, atomic_json, fetch, selected
from golden_prepare import prepare
from golden_accept import remote, template, test
from golden_releases import discover


def publish(image, catalog, state):
    path = state / image["key"] / "manifest.json"
    manifest = json.loads(path.read_text())
    if manifest.get("status") == "published":
        return
    candidate = manifest["candidate_template_id"]
    if manifest.get("status") != "promoted-awaiting-cleanup":
        if manifest.get("status") != "accepted":
            raise RuntimeError("Cannot publish an unaccepted candidate")
        result = remote(catalog, dict(
            action="promote", key=image["key"], vmid=image["template_id"],
            candidate_id=candidate, storage=catalog["storage"],
            path="/mnt/pve/heartogold/deepthot-images/"+image["key"]+"/prepared.qcow2",
        ))
        manifest.update(status="promoted-awaiting-cleanup", published_template=result)
        atomic_json(path,manifest)
    remote(catalog,dict(action="delete-candidate",key=image["key"],vmid=candidate))
    manifest.pop("candidate_template_id",None)
    manifest["status"]="published"
    atomic_json(path,manifest)
    print("PUBLISHED",image["key"],image["template_id"],flush=True)


def refresh(image, catalog, state, resume=False, publish_now=True):
    directory = state / image["key"]
    path = directory / "manifest.json"
    manifest = json.loads(path.read_text()) if path.exists() else {}
    if resume and manifest.get("status") in ["published", "promoted-awaiting-cleanup"]:
        if publish_now:
            publish(image,catalog,state)
        return
    # Recover stale acceptance from old versions as well as newly rejected updates.
    report_path=directory/"acceptance.json"
    if resume and manifest.get("status")=="accepted" and report_path.exists():
        report=json.loads(report_path.read_text())
        if report["tests"][0]["updates"]["pending"]:
            manifest["status"]="updates-pending"
    if resume and manifest.get("status")=="updates-pending":
        remote(catalog,dict(action="delete-candidate",key=image["key"],
               vmid=manifest["candidate_template_id"],discard_failed=True))
        manifest.pop("candidate_template_id",None)
        manifest["status"]="rebuild-required"
        atomic_json(path,manifest)
    if not resume and path.exists():
        manifest["status"]="refresh-requested"
        atomic_json(path,manifest)
    if not resume or manifest.get("status") not in ["prepared", "template-awaiting-tests", "accepted"]:
        fetch(image, state)
        prepare(image, catalog, state)
    manifest = json.loads(path.read_text())
    if manifest.get("status") != "accepted":
        template(image, catalog, state, candidate=True)
        test(image, catalog, state)
    report = json.loads(report_path.read_text())
    if report.get("status") != "passed" or report["tests"][0]["updates"]["pending"]:
        raise RuntimeError("Candidate has not passed acceptance with current packages")
    if publish_now:
        publish(image,catalog,state)


def refresh_set(images, catalog, state, resume=False, progress=None):
    # The acceptance barrier prevents a later build/test failure publishing a partial set.
    for image in images:
        key=image["key"]
        if progress is not None and key in progress["accepted"]:
            continue
        started=progress is None or key in progress["started"]
        if progress is not None and not started:
            progress["started"].append(key)
            # Invalidate an old published status before journalling this attempt.
            path=state/key/"manifest.json"
            if path.exists():
                manifest=json.loads(path.read_text())
                manifest["status"]="refresh-requested"
                atomic_json(path,manifest)
            atomic_json(state/"refresh-run.json",progress)
        refresh(image,catalog,state,resume and started,publish_now=False)
        if progress is not None:
            progress["accepted"].append(key)
            atomic_json(state/"refresh-run.json",progress)
    for image in images:
        publish(image,catalog,state)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state",type=Path,required=True)
    parser.add_argument("--catalog",type=Path,default=ROOT/"images/catalog.json")
    parser.add_argument("--image",action="append",default=[])
    parser.add_argument("--regenerate-retired",action="store_true")
    parser.add_argument("--resume",action="store_true")
    parser.add_argument("--discover",action="store_true")
    args=parser.parse_args()
    args.state.mkdir(parents=True,exist_ok=True)
    with (args.state/"refresh.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        journal=args.state/"refresh-run.json"
        if journal.exists() and not args.resume:
            raise ValueError("An interrupted refresh exists; inspect it and use --resume")
        catalog=json.loads(args.catalog.read_text())
        history=args.state/"release-catalog.json"
        if history.exists():
            cached=json.loads(history.read_text())
            known={x["key"]:x for x in cached["images"]}
            for entry in catalog["images"]:
                previous=known.get(entry["key"],{})
                known[entry["key"]]={**previous,**entry}
                if "active" in previous:
                    known[entry["key"]]["active"]=previous["active"]
            catalog["images"]=list(known.values())
        proposed=args.state/"proposed-catalog.json"
        if args.resume and journal.exists():
            catalog=json.loads(journal.read_text())["catalog"]
        elif args.resume and proposed.exists():
            if args.image or args.regenerate_retired:
                raise ValueError("Resume the whole proposed discovery catalogue without image overrides")
            catalog=json.loads(proposed.read_text())
        elif args.discover:
            if args.image or args.regenerate_retired:
                raise ValueError("Discovery and explicit retired/image selection are separate operations")
            catalog=discover(catalog)
            atomic_json(args.state/"proposed-catalog.json",catalog)
        if args.resume and journal.exists():
            progress=json.loads(journal.read_text())
            if args.image and set(args.image)!=set(progress["keys"]):
                raise ValueError("Resume the original image selection")
            catalog=progress["catalog"]
            entries={image["key"]:image for image in catalog["images"]}
            chosen=[entries[key] for key in progress["keys"]]
        else:
            chosen=selected(catalog,args.image,args.regenerate_retired)
            progress=dict(catalog=catalog,keys=[image["key"] for image in chosen],
                          started=[image["key"] for image in chosen] if args.resume else [],accepted=[])
            atomic_json(journal,progress)
        refresh_set(chosen,catalog,args.state,args.resume,progress=progress)
        atomic_json(history,catalog)
        proposed.unlink(missing_ok=True)
        journal.unlink(missing_ok=True)


if __name__=="__main__":
    main()
