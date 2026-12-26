# Authentik on Services

`services.yaml` calls `authentik.yaml`. Enable deployment with `authentik_manage=true` in private inventory after preparing the target. Supply a pinned current Authentik image, `AUTHENTIK_WEB__BASE_URL`, `AUTHENTIK_SECRET_KEY` and `AUTHENTIK_DB_PASSWORD` in the controller environment using direnv with a private `.envrc`, or set the corresponding variables through Ansible Vault. An ordinary Services run skips Authentik until the target opts in.

On a fresh host, prepare Docker and the Compose plugin before enabling the role. The role defaults to `/home/authentik` for Compose and `/home/authentik/data` for persistent Authentik files. It mounts media at `/data`, custom templates at `/templates`, certificates at `/certs` for the worker, and uses PostgreSQL; current Authentik does not need Redis. For an existing project, set the project/data directories to the current paths and use its current image, database name, database user, password, signing key and Base URL from the effective running configuration. Load the deployment's approved direnv environment before resolving its legacy Compose configuration. The fallback `.env` values can differ from the running credentials. Keep the existing signing key during adoption and plan any key rotation separately. Take a backup before the first apply. If the old containers are gone and their database volume remains, recover the existing project with its original settings before adopting it. The generated Compose file lives alongside the original, and existing credentials are checked before deployment. Outposts that require Docker API access need a separate configuration decision.

Use `--tags authentik --check` for targeted preview. For an isolated test, use the standalone playbook with a test inventory and set `authentik_host_group` to that inventory group. Keep the host override and application credentials in test inventory. Tags select tasks, while inventory selects the deployment target.

## Disposable installation rehearsal

Issue [#152](https://github.com/denebeim/mostly-harmless/issues/152) is the
authorized procedure for the one-time disposable `authentik-rehearsal` VM. Do
not substitute the existing Services host or infer its VM ID/address. Before
provisioning, the operator must verify a free VM ID and address against the
authoritative D009 address plan and live controller inventory, then use the
approved controller's existing credentials. Keep the rehearsal declaration,
passwords, signing key and complete inventory private. Configure the guest with
the standalone `authentik.yaml` playbook and `authentik_host_group` set to its
private inventory group; do not enable Authentik on `services.yaml`.

The reproducible happy path is: provision one newly allocated clean guest with
the existing VM automation (2 vCPU, 4 GiB RAM, 20 GiB disk maximum); install
Docker and Compose using the approved existing automation; set the private
rehearsal-only credentials; run `authentik.yaml`; set the initial `akadmin`
password using the generated rehearsal-only admin password; sign in through the
actual browser flow; verify an authenticated current-user API response, all
Compose container health, `/data` persistence across server/worker recreation
and readiness after restart; then run the same playbook again and require zero
changed tasks. Record redacted recaps and target/revision in #152. Do not
register FreeIPA, applications, or production DNS, and do not alter any
non-rehearsal VM.

The version-controlled nonsecret overrides are in
[`authentik-rehearsal.example.yaml`](authentik-rehearsal.example.yaml). Create a
private `0600` environment file outside the checkout with the included safe
generator. It uses `secrets.token_urlsafe` and exclusive `os.open` creation,
fails rather than overwriting an existing file, and records no secret values.
Keep that same file for both Ansible runs; never source production Authentik
secrets. Load the private file only in the controller process environment.
Example invocation (replace the private address locally, do not commit it):

```sh
export AUTHENTIK_REHEARSAL_HOST='<private-rehearsal-host-or-address>'
export AUTHENTIK_REHEARSAL_SSH_TARGET="ansible@${AUTHENTIK_REHEARSAL_HOST}"
python3 scripts/generate_authentik_rehearsal_env.py \
  /path/outside/checkout/authentik-rehearsal.env \
  --base-url "http://${AUTHENTIK_REHEARSAL_HOST}:9000"
set -a
. /path/outside/checkout/authentik-rehearsal.env
set +a
ansible-playbook -i inventory/proxmox.py install_docker.yaml \
  --limit authentik-rehearsal \
  -e '{"vm":{"name":"authentik-rehearsal","tags":["docker"]}}' \
  -e "ansible_host=${AUTHENTIK_REHEARSAL_HOST}" -e ansible_user=ansible \
  -e ANSIBLE_PIPELINING=false
ansible-playbook -i inventory/proxmox.py authentik.yaml \
  --limit authentik-rehearsal -e @authentik-rehearsal.example.yaml \
  -e "ansible_host=${AUTHENTIK_REHEARSAL_HOST}" \
  -e ANSIBLE_PIPELINING=false
printf '%s\n%s\n' "$AUTHENTIK_ADMIN_PASSWORD" "$AUTHENTIK_ADMIN_PASSWORD" |
  ssh "$AUTHENTIK_REHEARSAL_SSH_TARGET" \
    'sudo docker exec -i authentik-server-1 ak changepassword akadmin'
ansible-playbook -i inventory/proxmox.py authentik.yaml \
  --limit authentik-rehearsal -e @authentik-rehearsal.example.yaml \
  -e "ansible_host=${AUTHENTIK_REHEARSAL_HOST}" \
  -e ANSIBLE_PIPELINING=false
```

For #152, Joy authorized replacing the identified task-owned guest. Its
replacement was provisioned with Docker and task tags. Docker and Compose were
installed through `install_docker.yaml`; the run confirmed the guest was
reachable with passwordless sudo. Review corrections on PR #153 remove Redis,
pin the rehearsal example to `2026.11.1`, mount persistent media at `/data/media`,
set the target Base URL, and give initial migration health checks a bounded
longer wait. On the task VM, a media sentinel survived forced server/worker
container recreation; all three current containers (server, worker, PostgreSQL)
were healthy, and readiness returned HTTP 200. Browser automation signed in as
the rehearsal `akadmin`; an authenticated current-user API call returned HTTP
200 after recreation. Two consecutive corrected playbook runs each reported
zero changed tasks. Rehearsal secrets are local-only and not committed.
Production services, DNS, FreeIPA and applications were not changed.

The example's existing-project reconciliation flag is for an already-current
topology only. It does not authorize converting a legacy Authentik 2025.6.4
project to this current-release topology; ordinary Services runs remain
fail-closed and any legacy conversion must be handled separately.

## FreeIPA pilot draft

This is a local review draft for 2026.11.1. Rehearse on disposable systems
before enabling it. Do not change the independent local administrator or
the default password stage. Turning the worker mount off does not remove an
already imported source or revoke an existing session.

Use one protected controller variable file outside the public checkout.
All keys below have the prefix `authentik_freeipa_`.

- Set `uri` to the LDAPS hostname URL, `base_dn` to the directory suffix,
  `reader_uid` to the dedicated system account and `bind_dn` to its full DN
  below `cn=sysaccounts,cn=etc`. Set `ca_name` to a unique certificate-only
  object name. Verify the public CA fingerprint independently. The default
  `ca_src` is the controller's `/etc/ipa/ca.crt`.
- Use exact selectors such as `(&(objectClass=posixAccount)(uid=pilot))`
  and `(&(objectClass=groupOfNames)(cn=pilot-admins))` for `user_filter`
  and `group_filter`. Set `pilot_uuid` and `admin_group_uuid` to the two
  distinct lowercase IPA unique identifiers. No wildcard selectors.
- Supply `FREEIPA_PASSWORD` from the protected local secret only for the
  controller command. Do not put it in inventory, CLI arguments or logs.
  The worker receives the secret through its environment. Protect Docker
  access and the generated Compose file accordingly.

Use the pinned collection, system Python with python-ldap and an authorized
GSSAPI ticket. The controller reader check is:

```bash
.venv/bin/ansible-playbook -i localhost, ipa_authentik_reader.yaml --check -e @/private/pilot.yaml
```

An apply requires a separate explicit `authentik_freeipa_apply_to` equal to
the full URI. A missing reader cannot perform the bind check in check mode.
Require a successful existing-reader check before enabling the worker.
Unrelated ACIs are retained. Reader rule drift or missing protections on
an existing account require explicit review. Password rotation is separate.
The reader may see other membership DNs in the pilot's memberOf attribute.
The source imports only the approved group.

The [release schema](https://version-2026-11.goauthentik.io/blueprints/schema.json)
and [2026.11.1 OpenAPI](https://github.com/goauthentik/authentik/blob/version/2026.11.1/schema.yml)
omit group_matching_mode for LDAP sources. The model defaults to identifier.
For a new source verify identifier mode. For an existing source, accept
identifier or name_deny only after confirming the approved source/UUID link
and no same-name collision. Never accept name_link. name_deny refuses
same-name enrollment instead of linking it. Record the observed mode in
`authentik_freeipa_verified_group_matching_mode`; this records verification,
not a configuration change. Only then set
`authentik_freeipa_identifier_matching_verified` and `authentik_freeipa_enabled`
to true for a reviewed Authentik run.
The role mounts a certificate-only CA and blueprint read-only on the worker.
A successful Compose run does not prove that the worker imported the blueprint.

Rehearse a wrong UUID, an ordinary user, nested membership revocation and
regrant, local admin fallback during directory failure, restart persistence
and a second unchanged run. Check effective privileges after each sync.
Deletion is disabled, so a missing group alone does not guarantee revocation.

### Existing Mailcow mailbox

Optional `authentik_mailcow_enabled` reuses the client ID/secret already
configured for Mailcow generic OIDC. Provide the non-secret URL, approved
IPA username and exact existing mailbox address in protected site inputs
(`authentik_mailcow_url`, `authentik_mailcow_username`, and
`authentik_mailcow_mailbox`); supply `MAILCOW_OIDC_CLIENT_ID` and
`MAILCOW_OIDC_CLIENT_SECRET` privately. This requires the FreeIPA source and
synced pilot user. The application's single-user binding and private
email claim are restricted to the approved existing mailbox; the
directory's email address and other clients' claims remain unchanged.
No mailbox provisioning template is supplied. Keep Mailcow's TLS checks,
local administrator, mail transport and IMAP/SMTP settings intact.

Before adopting an existing mailbox, verify its old identity link and
backup Mailcow's configuration/database, then use Mailcow's supported
single-mailbox unlink action and log in with the intended IPA user to
create the new identity link. Do not clear every identity link. Confirm
webmail and independent local administration; test denied access and one
unchanged reconciliation. A successful Authentik Compose run alone does
not prove the blueprint or browser login succeeded. Disablement requires
explicit removal of the application/provider; disabling the mount does
not revoke existing sessions.
