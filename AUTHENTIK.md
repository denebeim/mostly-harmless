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
