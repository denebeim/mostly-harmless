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


def refresh(image, catalog, state, resume=False):
    directory = state / image["key"]
    path = directory / "manifest.json"
    manifest = json.loads(path.read_text()) if path.exists() else {}
    if resume and manifest.get("status") == "published":
        print("ALREADY ACCEPTED", image["key"], flush=True)
        return
    if resume and manifest.get("status") == "promoted-awaiting-cleanup":
        remote(catalog,dict(action="delete-candidate",key=image["key"],vmid=manifest["candidate_template_id"]))
        manifest.pop("candidate_template_id",None)
        manifest["status"]="published"
        atomic_json(path,manifest)
        return
    if not resume or manifest.get("status") not in ["prepared", "template-awaiting-tests", "accepted"]:
        fetch(image, state)
        prepare(image, catalog, state)
    manifest = json.loads(path.read_text())
    if manifest.get("status") != "accepted":
        template(image, catalog, state, candidate=True)
        test(image, catalog, state)
    report = json.loads((directory / "acceptance.json").read_text())
    if report["tests"][0]["updates"]["pending"]:
        raise RuntimeError("Candidate still has pending package upgrades; refusing promotion")
    manifest = json.loads(path.read_text())
    candidate = manifest["candidate_template_id"]
    result = remote(catalog, dict(
        action="promote",key=image["key"],vmid=image["template_id"],
        candidate_id=candidate,storage=catalog["storage"],
        path="/mnt/pve/heartogold/deepthot-images/"+image["key"]+"/prepared.qcow2",
    ))
    manifest.update(status="promoted-awaiting-cleanup",published_template=result)
    atomic_json(path,manifest)
    remote(catalog,dict(action="delete-candidate",key=image["key"],vmid=candidate))
    manifest.pop("candidate_template_id",None)
    manifest["status"]="published"
    atomic_json(path,manifest)
    print("PUBLISHED",image["key"],image["template_id"],flush=True)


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
        if args.discover:
            if args.image or args.regenerate_retired:
                raise ValueError("Discovery and explicit retired/image selection are separate operations")
            catalog=discover(catalog)
            atomic_json(args.state/"proposed-catalog.json",catalog)
        for image in selected(catalog,args.image,args.regenerate_retired):
            refresh(image,catalog,args.state,args.resume)
        atomic_json(history,catalog)


if __name__=="__main__":
    main()
