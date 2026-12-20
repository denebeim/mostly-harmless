# Deepthot Homepage acceptance candidate (#123)

This is real gethomepage/Homepage configuration, not a static dashboard clone.
It is **not deployed**, and does not modify the running arr Homepage, DNS,
Traefik, DMZ, Authentik, or downstream applications. Do not deploy to production
before acceptance and the existing change-control gates.

## Design contract

- Direct native service URLs (including all `*.local.deepthot.org`) stay
  exactly as they are today: same GUI, authentication and routes.
- Only a verified separate themed entry route receives a `dt_theme` hint from
  a Homepage click. It is presentation data, not an authentication credential.
  No global app stylesheet, cookie-based global styling, or native API rewrite.
  For an app that cannot isolate a themed route, use its unchanged native UI.
- The six approved aesthetic options, small illuminated selectors, full
  artwork, and random DON'T PANIC control are implemented in the candidate.
- Service columns use Homepage's settings and services configuration. Public
  gets only existing public content (blog and source project); add future
  community services after they actually exist. Household and admin have
  separate configurations and OIDC clients; only explicitly verified private
  services are added. Small related-interface tabs are per view.
- Private routes, widgets, credentials and infrastructure health data must
  never be shipped in the public config. No Docker socket is mounted.
- Admin links are not a security boundary; underlying services must enforce
  authorization regardless of which UI a user comes from.

## Controller staging (read-only discovery first)

1. Check the actual arr Homepage image/digest, port, mounts and compose path.
   Confirm the pinned candidate version supports Homepage's native OIDC
   (see https://gethomepage.dev/configs/authentication/); preserve arrangements
   for the existing gluetun/Traefik instance. Do not use a mutable latest tag.
2. Verify the existing `www/images` artwork files and actual service URLs.
   Copy `routes.example.json` outside the repo and add confirmed routes with no
   secrets. Direct URLs should have no `themed` flag; set it only for routes
   whose separate styling adapter and auth policy have been validated.
3. Generate a fresh candidate directory, never the production config:

   ```sh
   python3 ai-twiddles/homepage/prepare.py \
     --image 'ghcr.io/gethomepage/homepage@sha256:REPLACE_WITH_VERIFIED_DIGEST' \
     --routes /secure/local/path/routes.json \
     --output /tmp/deepthot-homepage-candidate
   cd /tmp/deepthot-homepage-candidate/public
   docker compose -p dt-homepage-public config --quiet
   docker compose -p dt-homepage-public up -d
   ```

   Preview via SSH tunnel to controller port 3070; no LAN/public listener.
   Candidate ports 3071/3072 require independently provisioned OIDC clients
   with Authentik policy restricted to household and admin respectively.
   Copy each `oidc.env.example` to `oidc.env`, chmod 600 and populate locally.
   Never commit those files. Configure the explicit redirect URI ending in
   `/api/auth/callback/homepage-oidc` for the actual candidate origin.
   If HTTP loopback or cookies are incompatible with the installed versions,
   use isolated TLS staging vhosts instead (adjust allowed hosts/external URLs
   and sign-in routing); do not weaken OAuth or cookie requirements.

4. Verify the actual rendered UI, including mobile, all six themes and
   artwork, columns, valid links and non-overlapping related-interface tabs.
   Stop staging with `docker compose -p dt-homepage-public down`; use separate
   compose project names for private instances too. No production cutover.

## SSO and themed routes

Native Homepage OIDC with automatic login is the proposed private-view gate.
The public sign-in points at the household candidate and should establish one
Authentik session, with role-based admin access separately authorized. A real
production design must use same-site HTTPS and edge-enforced route protections;
never trust an unverified header, a referrer, or the presence of a theme token.

- SOGo: current repo includes Mailcow's /SOGo → OIDC redirect
  (`roles/mailcow/files/site.sogo-sso.custom`). Test direct launch through the
  existing redirect with/without an Authentik session. Mail main tile = SOGo;
  preferences (/user) and admin/Rspamd tabs only where appropriate. Do not
  promise Rspamd can reuse Authentik merely because a reverse proxy gates it:
  the application has its own password boundary.
- For each other application, record actual supported OIDC/SAML/proxy auth
  and URL paths; test existing session, no session, forbidden role and logout.
  Do not bypass native authentication or substitute shared admin credentials.
- #98 owns the separately themed appliance-entry work. This candidate only
  passes the allowed theme token to explicitly configured routes. It does not
  implement appliance-specific adapters or claim that they already work.
  Preserve a theme through the Authentik redirect safely: test whether the
  candidate retains query/state, and if not implement a validated callback
  state flow restricted to the same application. Do not blindly alter redirects.

## Acceptance gates

- Public internet/incognito: no admin/household config, links, telemetry or
  credentials; private endpoints independently deny unauthenticated access.
- Household and Admin: actual group policies; forbidden roles fail closed.
- Authentik: first protected visit prompts at the themed front door if
  supported; subsequent compatible apps reuse SSO. Test SOGo first.
- For each themed app, compare native URL before/after: unchanged. Open
  directly and via Homepage in the same browser session; only themed origin
  changes presentation; all six options carry through where supported.
- No production DNS, router, compose or app config changes until user review,
  backup/snapshot, documented rollback, and explicit cutover approval.

Static checks in the cloud workspace validate Python/JS syntax and generated
config shape only. Live container, Homepage DOM compatibility, Authentik and
every downstream app still need controller tests.
