# Authentik on Services

`services.yaml` calls `authentik.yaml`. The private `pii/services/authentik.yml` inventory enables deployment and records the accepted version and effective non-secret settings. Supply `AUTHENTIK_SECRET_KEY` and `AUTHENTIK_DB_PASSWORD` in the controller environment using direnv with a private `.envrc`, or set the corresponding variables through Ansible Vault. Credentials remain local.

On a fresh host, prepare Docker and the Compose plugin before enabling the role. For an existing project, set `authentik_project_dir` and `authentik_data_dir` to the current paths and use its current image, database name, database user, password and signing key from the effective running configuration. Load the deployment's approved direnv environment before resolving its legacy Compose configuration. The fallback `.env` values can differ from the running credentials. Keep the existing signing key during adoption and plan any key rotation separately. Confirm that the existing named volumes are `authentik_database` and `authentik_redis`, that mounted application data is accounted for, and whether the worker should be enabled. Take a backup before the first apply. If the old containers are gone and their volumes remain, recover the existing project with its original settings before adopting it. The generated Compose file lives alongside the original, and existing credentials are checked before deployment. Outposts that require Docker API access need a separate configuration decision.

Use `ansible-playbook services.yaml --tags authentik --check` for targeted preview and `ansible-playbook services.yaml --tags authentik` only after owner approval. The import and Authentik play carry the tag, excluding DNS and VM plays. For an isolated test, use the standalone playbook with a test inventory and set `authentik_host_group` to that inventory group. Keep the host override and application credentials in test inventory.

## Authentik upgrade preparation (ticket #149)

The role accepts explicit stage values from the private inventory. Ordinary Services runs converge on its accepted stage; it must be advanced with the verified current version after each completed/approved release. The authoritative catalog is `authentik_upgrade_catalog` in role defaults and is read by the transition validator. The supported chain is 2025.6.4 → 2025.8.6 → 2025.10.4 → 2025.12.6 → 2026.2.7 → 2026.5.10 → 2026.8.7 → 2026.11.1. The role refuses downgrades and skips; same-version reconciliation is allowed. Joy approves the next version before the private desired stage is advanced. The release catalog is authoritative in role defaults and consumed directly by the validator. At 2025.10 Redis is omitted from Compose, while the existing named volume remains untouched. At 2025.12 the application data mount changes from `/media` to `/data/media`; the `/data` container mount must be backed by the dedicated `authentik_data_dir`, never by the deployment directory containing `.envrc` or Compose files. Confirm the existing `/media` host source from Docker inspection and copy its contents into the dedicated data directory before the first stage. Do not delete the original source.

### Owner-supervised stage procedure

1. On the Services host, inspect the actual Compose project, image and mount sources without printing environment variables or secrets:

   ```sh
   cd /home/authentik/deployments/authentik
   SERVER_CID=$(docker ps -q --filter label=com.docker.compose.project=authentik --filter label=com.docker.compose.service=server)
   test -n "$SERVER_CID"
   docker inspect "$SERVER_CID" --format 'image={{.Config.Image}}{{range .Mounts}}{{printf "\n%s -> %s" .Source .Destination}}{{end}}'
   docker ps --filter label=com.docker.compose.project=authentik --format '{{.Label "com.docker.compose.service"}} {{.Image}}'
   docker volume inspect authentik_database authentik_redis
   ```

   Stop if the server does not report 2025.6.4, PostgreSQL is not `16-alpine` on `authentik_database`, Redis is absent/not using `authentik_redis`, or the live `/media` source differs from private `authentik_legacy_media_dir`. There must be no external outpost to upgrade; this deployment is embedded-outpost-only.
2. Back up VM 202 to PBS and verify its snapshot exists:

   ```sh
   vzdump 202 --mode snapshot --storage pbs --compress zstd
   pvesm list pbs --content backup --vmid 202
   ```

   Also make a restricted PostgreSQL and data backup on the Services host. Keep `AUTHENTIK_SECRET_KEY` and `AUTHENTIK_DB_PASSWORD` loaded only from the local secret environment; never place them in command arguments or output:

   ```sh
   set -eu
   cd /home/authentik/deployments/authentik
   command -v docker >/dev/null
   command -v tar >/dev/null
   command -v pg_restore >/dev/null
   command -v rsync >/dev/null
   umask 077
   BACKUP_DIR="/home/authentik/backups/authentik-$(date -u +%Y%m%dT%H%M%SZ)"
   install -d -m 0700 "$BACKUP_DIR"
   SERVER_CID=$(docker ps -q --filter label=com.docker.compose.project=authentik --filter label=com.docker.compose.service=server)
   WORKER_CID=$(docker ps -q --filter label=com.docker.compose.project=authentik --filter label=com.docker.compose.service=worker)
   POSTGRES_CID=$(docker ps -q --filter label=com.docker.compose.project=authentik --filter label=com.docker.compose.service=postgresql)
   test -n "$SERVER_CID" && test -n "$POSTGRES_CID"
   docker exec "$POSTGRES_CID" pg_dump -U authentik -d authentik -Fc > "$BACKUP_DIR/authentik.dump"
   docker exec "$POSTGRES_CID" pg_dumpall -U authentik --globals-only > "$BACKUP_DIR/postgres-globals.sql"
   DATA_SOURCE=$(docker inspect "$SERVER_CID" --format '{{range .Mounts}}{{if eq .Destination "/data"}}{{.Source}}{{end}}{{end}}')
   MEDIA_SOURCE=$(docker inspect "$SERVER_CID" --format '{{range .Mounts}}{{if eq .Destination "/media"}}{{.Source}}{{end}}{{end}}')
   TEMPLATE_SOURCE=$(docker inspect "$SERVER_CID" --format '{{range .Mounts}}{{if eq .Destination "/templates"}}{{.Source}}{{end}}{{end}}')
   CERT_SOURCE=
   if test -n "$WORKER_CID"; then
     CERT_SOURCE=$(docker inspect "$WORKER_CID" --format '{{range .Mounts}}{{if eq .Destination "/certs"}}{{.Source}}{{end}}{{end}}')
   fi
   if test -z "$CERT_SOURCE"; then
     echo "worker /certs mount is required by the managed configuration" >&2
     exit 1
   fi
   if test -n "$DATA_SOURCE"; then
     test -d "$DATA_SOURCE"
     FILE_SOURCES="$DATA_SOURCE"
   else
     test -n "$MEDIA_SOURCE" && test -d "$MEDIA_SOURCE"
     FILE_SOURCES="$MEDIA_SOURCE"
   fi
   test -n "$TEMPLATE_SOURCE" && test -n "$CERT_SOURCE"
   test -d "$TEMPLATE_SOURCE" && test -d "$CERT_SOURCE"
   tar --xattrs --acls --numeric-owner -cpf "$BACKUP_DIR/authentik-files.tar" -C / "$FILE_SOURCES" "$TEMPLATE_SOURCE" "$CERT_SOURCE" \
      /home/authentik/deployments/authentik/compose.managed.yaml \
      /home/authentik/deployments/authentik/.envrc
   pg_restore --list "$BACKUP_DIR/authentik.dump" >/dev/null
   test -s "$BACKUP_DIR/postgres-globals.sql"
   tar -tf "$BACKUP_DIR/authentik-files.tar" >/dev/null
   ```

3. Copy (do not move or delete) existing media to the isolated data directory after checking the inspected source is the expected old mount:

   ```sh
   set -eu
   PROJECT=/home/authentik/deployments/authentik
   DATA="$PROJECT/data"
   SERVER_CID=$(docker ps -q --filter label=com.docker.compose.project=authentik --filter label=com.docker.compose.service=server)
   MEDIA_SOURCE=$(docker inspect "$SERVER_CID" --format '{{range .Mounts}}{{if eq .Destination "/media"}}{{.Source}}{{end}}{{end}}')
   test -n "$SERVER_CID"
   test -d "$MEDIA_SOURCE"
   install -d -o 1000 -g 1000 -m 0750 "$DATA/media"
   rsync -aHAX --numeric-ids "$MEDIA_SOURCE/" "$DATA/media/"
   rsync -aHAXn --numeric-ids --delete "$MEDIA_SOURCE/" "$DATA/media/"
   ```

   Review the dry-run output; it must show no missing source data. Confirm disk usage and file ownership against the backup and source before setting `authentik_2025_12_media_migration_ready=true`. Existing media remains at its original path as a recovery copy. The new deployment mount is only `$PROJECT/data:/data`; `.envrc` and Compose files remain outside containers.
4. Before an apply, run the ordinary Services playbook in check mode using the private stage already set to the next approved version. The inventory records the observed version and desired stage; do not pass an override to skip that guard:

   ```sh
   ansible-playbook services.yaml --tags authentik --check
   ```

   Apply only after Joy approves that one transition:

   ```sh
   ansible-playbook services.yaml --tags authentik
   ```

   The role's bounded `wait_timeout` and single ready-health retry task run inside this invocation. Deterministic template rendering is covered; a true two-run Ansible idempotence check against a disposable target remains pending. Do not poll with separate commands. On failure, collect one diagnostic bundle (`docker compose ... logs --no-color --tail=200`) and stop; do not advance. After successful verification, update private `authentik_current_version` to the observed image version and set `authentik_upgrade_stage` to exactly the next approved stage. Each normal Services run then converges on that one accepted stage.
5. Verify in one bounded command invocation:

   ```sh
   cd /home/authentik/deployments/authentik
   docker compose -p authentik -f compose.managed.yaml ps
   docker compose -p authentik -f compose.managed.yaml logs --no-color --tail=200 server worker
   curl --fail --silent --show-error --max-time 10 http://127.0.0.1:9000/-/health/ready/
   ```

   Then verify Admin UI version, native emergency login and existing Authentik registrations. Check Mailcow login and any other still-supported relying applications. Stop on failed migrations, health, login or preserved-registration checks. Do not advance to the next release without a new approval.
6. Restore only with Joy's authorization. First stop the stack and save a diagnostic copy of the failed state; restore the PBS VM backup as a new VM ID for rehearsal, or use a reviewed in-place VM restore plan. For database-only restoration after selecting the matching pre-upgrade VM/files/configuration, use:

   ```sh
   cd /home/authentik/deployments/authentik
   BACKUP_DIR=/home/authentik/backups/RESTORE_POINT
   test -s "$BACKUP_DIR/authentik.dump" && test -s "$BACKUP_DIR/authentik-files.tar"
   command -v pg_restore >/dev/null
   POSTGRES_CID=$(docker ps -q --filter label=com.docker.compose.project=authentik --filter label=com.docker.compose.service=postgresql)
   test -n "$POSTGRES_CID"
   docker compose -p authentik -f compose.managed.yaml stop server worker
   docker exec "$POSTGRES_CID" dropdb -U authentik --if-exists authentik
   docker exec "$POSTGRES_CID" createdb -U authentik -O authentik authentik
   docker exec -i "$POSTGRES_CID" pg_restore -U authentik -d authentik --no-owner < "$BACKUP_DIR/authentik.dump"
   tar --xattrs --acls --numeric-owner -xpf "$BACKUP_DIR/authentik-files.tar" -C /
   ```

   Restore the matching `authentik-files.tar` archive and pinned Compose/image together before starting the server; before applying any pre-2025.12 image, also run the release-specific duplicate-group-name and permissions checks in the linked release notes. Never start the old image against a database already migrated by a newer release. Authentik does not support database downgrade. `RESTORE_POINT` must be replaced with the exact verified backup directory chosen before the operation.

Official references: [upgrade guide](https://docs.goauthentik.io/install-config/upgrade/), [release notes](https://docs.goauthentik.io/releases/), and version-specific release pages linked there. The sequence above is a preparation plan, not authorization to deploy.
