# Homepage acceptance candidate (#123)

Real gethomepage/Homepage config, not a static dashboard clone. This candidate
does not change running services, DNS, Traefik, Authentik, or any native GUI.

## One source of site configuration

The public code contains no actual deployment endpoints. The pinned private
submodule provides `network/domains.json`, `network/hosts.csv`, and
`homepage/catalog.json`. The generator verifies the clean, matching gitlink
and validates the committed domain/host inputs before rendering anything.
Never read a floating branch or add a local untracked override.

The catalog declares each named service origin once, then references that
service key from tiles and related-interface tabs. Local origin labels must
exist in canonical hosts.csv; qualified names are derived from the private
domain model. Parent-domain aliases are explicit catalog entries, not VM
host identity. The initial catalog includes only existing public destinations
and the documented webmail entry; confirm those paths live and reconcile
service alias definitions across their owning automation before adding more.
The empty admin group is intentional until the controller verifies routes.
`routes.example.json` is synthetic schema documentation, not deployment input.

Public, household and admin are separate Homepage containers/configs. Never
mount the private repo or Docker socket in a Homepage container. Only a
verified separate themed service origin may carry the theme hint. Native
local URLs and global application UI settings remain unchanged. No theme
token grants access. Authenticate and authorize separately at each app.

## Stage the candidate

On the LAN controller, check out the candidate branch and initialize the
pinned private submodule, then inspect the installed Homepage version and
verify native OIDC support (https://gethomepage.dev/configs/authentication/).
Keep the existing Homepage container and proxy intact.

```sh
git submodule update --init --recursive
python3 scripts/check_private_checkout.py
python3 ai-twiddles/homepage/prepare.py \
  --image 'ghcr.io/gethomepage/homepage@sha256:REPLACE_WITH_VERIFIED_DIGEST' \
  --output /tmp/homepage-acceptance --lan-stage
```

The output is private and outside the checkout; do not commit it. Without
`--lan-stage`, the candidate uses loopback origins for an isolated preview.
With it, local vhosts are derived from the catalog's staging labels and
canonical local domain; the operator-only `staging-origins.json` lists
intended origins and loopback ports. Verify that those hosts are available
and TLS is valid before registering isolated internal DNS/proxy routes.
This script does not register any. Do not bypass the #127 network acceptance
guard or deploy changes to DNS/DHCP via this candidate.

Install only separately provisioned Authentik OIDC clients for household and
admin with corresponding group restrictions. Copy each `oidc.env.example`
to `oidc.env`, chmod 600, provide secrets from the local secret store. Register
each actual HTTPS callback ending in `/api/auth/callback/homepage-oidc`.
Never commit the env files. Use the verified native OIDC version and configure
the proxy's forwarded headers and access policies; do not weaken cookies
or OAuth.

For the public candidate:

```sh
cd /tmp/homepage-acceptance/public
docker compose -p homepage-accept-public config --quiet
docker compose -p homepage-accept-public up -d
```

Use separate compose project names for the private instances. Bindings stay
loopback; proxy the appropriate candidate on approved LAN-only origins.
Stop candidate via corresponding `docker compose -p NAME down`. Existing
production URLs remain unaffected.

## SSO and verification

- Authentik login: first protected visit must authenticate, then reuse
  Authentik SSO on compatible apps. Verify actual allowed/denied groups.
- Mailcow: existing SOGo OIDC redirect is documented in its owning role.
  Main tile opens SOGo; mailbox preferences are a related tab. Verify real
  session reuse and native authorization. Rspamd retains its own password
  boundary unless supported SSO is proven. No shared admin credentials.
- #98 owns separate appliance-entry adapters. This generator sends the
  validated harmless theme hint only to explicit themed targets. It does
  not modify the native applications or claim adapters are deployed.
- Check six theme options, full artwork, compact selectors, columns and
  related tabs on desktop/mobile. Compare ordinary versus themed URLs
  within the same browser session. Verify auth callback/state, logout,
  role denial, and public config separation. No public infrastructure
  widgets, private config, or secrets.
- Run `python3 -m unittest discover -s ai-twiddles/homepage -p test_prepare.py`
  for synthetic model/generation tests; actual render, authentication and
  local staging still need controller verification.

No public cutover before visual acceptance, rollback plan, backup/snapshot
and explicit approval.
