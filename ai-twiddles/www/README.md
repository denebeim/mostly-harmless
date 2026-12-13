# Deepthot landing page

Open `index.html` for the landing-page preview. Edit “How we got here” in [`content/history.md`](content/history.md). The playbook renders that document into `history.html` using [the page template](templates/history.html.j2). Real Time uses the same April 1, 2020 epoch as Blogger. The calendar preference is stored per hostname. Full-size artwork lives in Joy’s `~/Pictures/Deepthot`. The `images/` directory holds the reduced WebP files served by the site.

Run the playbook from the repository root on the controller. The DMZ host needs Docker Compose and the existing Traefik `proxy` network. The controller needs the `community.docker` collection from the repository requirements. Traefik's existing TLS certificate must cover `www.deepthot.org`.

```sh
python3 scripts/log-session.py .venv/bin/ansible-playbook \
  -i dmz.local.deepthot.org, -u ansible ai-twiddles/www/deploy.yaml
```

The playbook renders the history Markdown on the controller, copies the public assets, reconciles the nginx container, and checks both the landing page and history page over HTTPS. Nginx serves the rendered output directly.

The apex must still redirect to `https://mastodon.deepthot.org/`. To remove the `www` route and stop its nginx container, run `sudo -n docker compose down` from the deployment directory on DMZ.

## LAN infrastructure

The landing page loads `/_lan/infrastructure.json` on its own origin. The
infrastructure cards use the active room's colors and typography, including
when the room changes. Each card opens the appliance's native HTTPS origin for
its own sign-in. The room styling ends at that navigation. This keeps the
appliance's cookies, origins, redirects and anti-framing policy in effect.
Review any future vendor-supported theming against the requirement to preserve
the native direct UI. Only consider an embedded console if the appliance
already permits framing and its authentication works in that context.

The optional Compose overlay stores the directory outside the public nginx
document root and exposes it through a separate nginx service on the existing
Docker proxy network. That service publishes no host port and assumes trusted
membership of the Docker proxy network. Keep client networks from routing to
container IPs. Traefik v3 selects the service only for the exact www host and
path and a connection client in `192.168.42.0/24`. Its
[ClientIP matcher](https://doc.traefik.io/traefik/v3.0/routing/routers/)
does not derive the match from HTTP forwarding headers. The public site
has no directory file, and the directory response has `private, no-store`.
The route carries links only. Appliance authorization and authentik's existing
public issuer, sign-in flows and callbacks stay on their existing routes.

### Enable in acceptance

1. Verify the real Traefik entrypoint and access logs with requests from the LAN
   and an external network against the public address. Confirm the LAN client
   arrives with its original LAN address, and that no public path, Docker
   ingress, source NAT, trusted PROXY protocol sender, or other proxy makes a
   public request appear to come from the allowed subnet. If the LAN needs a
   BIND view for `www`, retain the same HTTPS hostname and certificate.
   Leave the overlay disabled if the source address cannot distinguish the
   two paths. Bypass any shared cache for the directory path.
2. In an untracked vars file, set `deepthot_www_lan_enabled: true` and
   `deepthot_www_lan_services` to a list of rows with exactly `name`,
   `description` and `url`. Include one row each named `PVE`, `PBS`, `IPA`,
   `authentik` and `TrueNAS`. Add a row for another dashboard once its HTTPS
   URL and intended audience are verified. Use the existing approved native
   browser URLs, without credentials, tokens or callback parameters. For example,
   an IPA row's URL is `https://ipa.local.deepthot.org/ipa/ui/`. Give the file
   to the deployment playbook with `-e @/path/to/private-vars.yaml` in acceptance
   only. The default deployment omits the overlay and removes the optional
   service from this Compose project if it was previously enabled.
3. From the LAN, request the directory directly. Expect 200, JSON, all verified
   entries, and `Cache-Control: private, no-store`. Visit the page, check each of
   the six rooms and switch rooms while the cards are visible. Open each card,
   test the native sign-in and compare it with the direct appliance URL.
4. From outside the LAN, check that the public page and history still return 200
   and the apex still redirects to Mastodon. The directory must return 404, even
   when requesting the origin directly with the correct hostname, or when
   supplying forged `Forwarded`, `X-Forwarded-For`, `X-Real-IP` and
   `CF-Connecting-IP` values from the LAN subnet. Repeat with IPv6 where
   reachable and after warming the directory from the LAN. Check an existing
   public authentik sign-in and callback. An unexpected public 200 means remove
   the overlay immediately and diagnose the ingress before retrying.

### Verification for #98

- The LAN DMZ origin served www over HTTPS and its live script contained
  all six room themes. The origin runs Traefik 3.5.3. The same origin
  returned 502 for the apex from this workstation, so verify the Mastodon
  redirect on the public path and record the baseline before rollout.
- The controller received a TLS-verified 200 from IPA's UI. The LAN DMZ
  origin redirected `https://auth.deepthot.org/` to a TLS-verified
  authentik sign-in page. Public and relying-party callback checks remain
  part of acceptance.
- PVE on 8006 and PBS on 8007 presented appliance certificates. Their
  LAN FQDNs did not match the certificates, and the matching short names
  failed trust validation. The running TrueNAS guest's LAN address had a
  reverse DNS name, but its certificate was valid only for `localhost`.
  Use the established browser hostname and trusted CA for each appliance.
  Eddie's HTTPS endpoint did not respond from this workstation.
- Ansible, Compose, JavaScript and whitespace checks passed. A loopback
  test with Traefik 3.6.1 and nginx 1.28.3 substituted local listen addresses,
  a local allowlist and fixture destinations. It verified the allowed
  GET and no-store header, off-LAN and forged-header 404 responses, a
  denied POST and the exact path. Headless Firefox verified five native
  launch links across all six themes and no entries on the public-only
  backend. The fixture used HTTP on loopback, so it does not validate
  production TLS, network address preservation or public reachability.

Terminal Void bundles Viacheslav Slavinsky's [GlassTTY VT220](https://github.com/svofski/glasstty/tree/2bed112c6844db70fbd857ab138d3fc283439102)
under [The Unlicense](Glass_TTY_VT220.LICENSE).
