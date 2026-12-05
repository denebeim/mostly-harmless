#!/usr/bin/env python3
"""Build and validate clean Proxmox cloud images from an explicit release catalogue."""
import argparse
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
from urllib.parse import urljoin, urlparse

ROOT = Path(__file__).resolve().parents[1]


def run(*args, capture=False, **kwargs):
    print("+", " ".join(str(x) for x in args), flush=True)
    return subprocess.run([str(x) for x in args], check=True, text=True,
                          stdout=subprocess.PIPE if capture else None, shell=False, **kwargs)


def atomic_json(path, data):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, indent=2) + "\n")
    os.replace(temporary, path)


def download(url, destination):
    if not url.startswith("https://"):
        raise ValueError("Only HTTPS upstream sources are accepted")
    partial = destination.with_suffix(destination.suffix + ".part")
    run("curl", "--proto", "=https", "--proto-redir", "=https", "-4", "--fail", "--location", "--retry", "3",
        "--connect-timeout", "20", "--max-time", "3600",
        "--silent", "--show-error", "--output", partial, url)
    os.replace(partial, destination)


def checksum_for(text, filename):
    for line in text.splitlines():
        match = re.fullmatch(r"([a-fA-F0-9]{64}|[a-fA-F0-9]{128})\s+\*?(.+)", line)
        if match and match[2].removeprefix("./") == filename:
            return ("sha256" if len(match[1]) == 64 else "sha512"), match[1].lower()
        match = re.fullmatch(r"SHA(256|512) \((.+)\) = ([a-fA-F0-9]+)", line)
        if match and match[2] == filename:
            return "sha" + match[1], match[3].lower()
    raise ValueError("No exact checksum entry for " + filename)


def digest(path, algorithm="sha256"):
    h = hashlib.new(algorithm)
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(image, state):
    directory = state / image["key"]
    directory.mkdir(parents=True, exist_ok=True)
    upstream = directory / "upstream.qcow2"
    checksum = directory / image["checksum"]
    download(urljoin(image["url"], image["checksum"]), checksum)
    verification = "official HTTPS checksum"
    if image.get("signature"):
        signature = directory / image["signature"]
        download(urljoin(image["url"], image["signature"]), signature)
        if image.get("keyring"):
            keyring = Path(image["keyring"])
        else:
            # Keys are bootstrapped from the distribution's own HTTPS endpoint.
            # The fingerprint is recorded; pin it in the catalogue after review.
            key = directory / "upstream-public-key.asc"
            download(image["public_key"], key)
            home = directory / "gnupg"
            home.mkdir(mode=0o700, exist_ok=True)
            run("gpg", "--homedir", home, "--batch", "--import", key)
            listing = run("gpg", "--homedir", home, "--batch", "--with-colons",
                          "--fingerprint", capture=True).stdout
            fingerprints = [line.split(":")[9] for line in listing.splitlines() if line.startswith("fpr:")]
            if not image.get("signing_fingerprint"):
                raise ValueError("New Rocky release requires a verified signing_fingerprint in the catalogue")
            if image["signing_fingerprint"] not in fingerprints:
                raise ValueError("Unexpected Rocky signing-key fingerprint")
            keyring = home / "pubring.kbx"
        run("gpgv", "--keyring", keyring, signature, checksum)
        verification = "signed official checksum"
    elif checksum.read_text().startswith("-----BEGIN PGP SIGNED MESSAGE-----"):
        keyring = state / "debian-role-keys.gpg"
        if not keyring.exists():
            raise ValueError("Debian signing keyring is required at " + str(keyring))
        run("gpgv", "--keyring", keyring, checksum)
        verification = "signed official checksum"
    algorithm, expected = checksum_for(checksum.read_text(), Path(urlparse(image["url"]).path).name)
    if not upstream.exists() or digest(upstream, algorithm) != expected:
        download(image["url"], upstream)
    if digest(upstream, algorithm) != expected:
        raise ValueError("Image checksum mismatch for " + image["key"])
    info = json.loads(run("qemu-img", "info", "--output=json", upstream, capture=True).stdout)
    if info.get("backing-filename"):
        raise ValueError("Upstream image unexpectedly depends on a backing file")
    manifest = {
        "key": image["key"], "url": image["url"], "checksum": expected,
        "checksum_algorithm": algorithm, "verification": verification,
        "fetched_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "upstream_virtual_size": info["virtual-size"], "status": "verified-download",
        "signing_fingerprint": image.get("signing_fingerprint"),
    }
    atomic_json(directory / "manifest.json", manifest)
    print("VERIFIED", image["key"], info["virtual-size"], flush=True)
    return upstream


def selected(catalog, keys, regenerate=False):
    images = catalog["images"]
    known = {x["key"] for x in images}
    if len(known) != len(images):
        raise ValueError("Duplicate image key")
    ids = [x["template_id"] for x in images]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate template ID")
    if keys and not set(keys) <= known:
        raise ValueError("Unknown image selection")
    return [x for x in images if (x["key"] in keys if keys else x["active"])
            and (x["active"] or regenerate)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["plan", "fetch"])
    parser.add_argument("--catalog", type=Path, default=ROOT / "images/catalog.json")
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--image", action="append", default=[])
    parser.add_argument("--regenerate-retired", action="store_true")
    args = parser.parse_args()
    args.state.mkdir(parents=True, exist_ok=True)
    with (args.state / "pipeline.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        catalog = json.loads(args.catalog.read_text())
        for image in selected(catalog, args.image, args.regenerate_retired):
            if args.action == "plan":
                print(json.dumps(image))
            else:
                fetch(image, args.state)


if __name__ == "__main__":
    main()
