# Mailcow Role

Provisions and converges Mailcow (`mailcow-dockerized`) on VM 206 (`192.168.42.16`) per D010 and D013.

## What it manages

- **Mailcow stack (`install.yaml`):** Clones `mailcow-dockerized` at `mailcow_repo_version`, preserves existing DB/Redis credentials (or generates new ones on bare-ground builds without printing secrets), renders `mailcow.conf`, sets `myhostname` in `data/conf/postfix/extra.cf`, and runs `docker compose up -d`.
- **TLS (`tls.yaml`):** Installs `certbot` and `python3-certbot-dns-cloudflare`, writes `/etc/letsencrypt/cloudflare.ini` (`0600`) when `mailcow_cloudflare_api_token` is set, installs `/etc/letsencrypt/renewal-hooks/deploy/mailcow-ssl.sh`, enables `certbot.timer`, and issues `mail.deepthot.org` if missing.
- **Cloudflare DNS (`cloudflare.yaml`, opt-in via `-e mailcow_manage_cloudflare=true`):** Reconciles DNS-only `A mail.deepthot.org`, `MX deepthot.org`, single `v=spf1` TXT record (removing duplicates), and `_dmarc.deepthot.org` TXT.
- **Router NAT (`router_nat.yaml`, opt-in via `-e mailcow_manage_router_nat=true`):** Ensures MikroTik RouterOS `dstnat` rules for TCP ports `25`, `587`, `465`, `143`, and `993` → `192.168.42.16`.

## Example run

```bash
source .envrc
CLOUDFLARE_API_TOKEN=... python3 scripts/log-session.py \
  .venv/bin/ansible-playbook mailcow.yaml \
  -e mailcow_manage_cloudflare=true \
  -e mailcow_manage_router_nat=true
```
