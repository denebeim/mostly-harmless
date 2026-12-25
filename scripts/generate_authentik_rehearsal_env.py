#!/usr/bin/env python3
"""Create a fresh, private Authentik rehearsal environment file."""

import argparse
import os
import secrets
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path, help="new environment file outside the checkout")
    parser.add_argument("--base-url", required=True, help="private rehearsal URL, including scheme and port")
    args = parser.parse_args()
    if not args.base_url.startswith(("http://", "https://")) or any(c.isspace() for c in args.base_url):
        parser.error("--base-url must be an HTTP(S) URL without whitespace")
    path = args.path.expanduser().resolve()
    if Path.cwd().resolve() == path or Path.cwd().resolve() in path.parents:
        parser.error("store rehearsal credentials outside the repository checkout")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    fd = os.open(path, flags, 0o600)
    values = (
        f"AUTHENTIK_DB_PASSWORD={secrets.token_urlsafe(48)}\n"
        f"AUTHENTIK_SECRET_KEY={secrets.token_urlsafe(64)}\n"
        f"AUTHENTIK_ADMIN_PASSWORD={secrets.token_urlsafe(32)}\n"
        f"AUTHENTIK_WEB__BASE_URL={args.base_url}\n"
    )
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        stream.write(values)
    print(f"Created private rehearsal environment file: {path} (mode 0600)")


if __name__ == "__main__":
    main()
