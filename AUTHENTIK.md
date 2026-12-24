# Authentik on Services

`services.yaml` calls `authentik.yaml`. Enable deployment with `authentik_manage=true` in private inventory after preparing the target. Supply `AUTHENTIK_IMAGE` as a pinned current stable Authentik image, plus `AUTHENTIK_SECRET_KEY` and `AUTHENTIK_DB_PASSWORD`, in the controller environment using direnv with a private `.envrc`, or set the corresponding variables through Ansible Vault. An ordinary Services run skips Authentik until the target opts in.

On a fresh host, prepare Docker and the Compose plugin before enabling the role. For an existing project, set `authentik_project_dir` and `authentik_data_dir` to the current paths and use its current image, database name, database user, password and signing key from the effective running configuration. Load the deployment's approved direnv environment before resolving its legacy Compose configuration. The fallback `.env` values can differ from the running credentials. Keep the existing signing key during adoption and plan any key rotation separately. Confirm that the existing named volumes are `authentik_database` and `authentik_redis`, that mounted application data is accounted for, and whether the worker should be enabled. Take a backup before the first apply. If the old containers are gone and their volumes remain, recover the existing project with its original settings before adopting it. The generated Compose file lives alongside the original, and existing credentials are checked before deployment. Outposts that require Docker API access need a separate configuration decision.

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
`authentik_manage`, host-group and rehearsal-only credentials; run
`authentik.yaml` once; check all Compose containers are healthy and the guest's
`http://<private-address>:9000/` login interface responds; run the same playbook
again and require zero changed tasks. Record redacted command summaries and
target/revision in #152. Do not register FreeIPA, applications, or production
DNS, and do not alter any non-rehearsal VM.

For #152, Joy authorized replacing the identified task-owned guest. Its
replacement was provisioned with Docker and task tags. Docker and Compose were
installed through `install_docker.yaml`; the run confirmed the
guest was reachable with passwordless sudo. The standalone playbook deployed
Authentik `2026.11.1` after one initial startup wait for migrations. Verified
container status is healthy for server, worker, PostgreSQL and Redis; the
readiness endpoint returned HTTP 200 and the initial setup/login interface
returned HTTP 200. A subsequent first convergence and a second identical
convergence both completed with zero changed tasks. The rehearsal secrets are
local-only and were not committed. Production services, DNS, FreeIPA and
applications were not changed.
