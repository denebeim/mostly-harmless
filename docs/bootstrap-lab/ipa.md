# Magrathea IPA server

Tracks [#73](https://github.com/denebeim/mostly-harmless/issues/73) under the
[foundation](foundation.md). This is the first server in the isolated lab.
The entrypoint does not create a VM or change any production host.

## Controller-only plan

From the checkout, with the repository's controller dependencies:

```sh
ansible-playbook -i docs/bootstrap-lab/ipa-inventory-example.ini \
  magrathea_ipa.yaml -e @docs/bootstrap-lab/ipa-example.yaml --check
```

The example is synthetic. The plan does not contact the guest. It requires
one explicit lab target and validates the domain, realm, static address format,
and inventory endpoint. It does not prove isolation or inspect a NAS.

## Before any authorized apply

Confirm the isolated Proxmox bridge, known guest SSH host key, private target
inventory, expected machine ID captured independently, healthy time sync,
and a supported Rocky 9 build. The guest must have one interface and no
gateway route; arrange package access within the lab (or stage signed
packages). The IPA FQDN must resolve only to the guest's static address.
Check cloud-init's host-file settings if it adds the FQDN to loopback.

Arrange lab-only bootstrap DNS before apply. The forward zone lookup needs
an SOA for a parent of the new IPA zone and a negative answer for the
new zone itself. A non-forwarding lab resolver can supply these answers.
The play checks the resolver before invoking the installer. Return the
guest to its own DNS service after installation and remove temporary
resolver access.
Prepare a suitable firewall policy independently. Do not give the guest
access to production shares, DNS or the private controller inventory.
DNS recursion or IPv6 is not a substitute for enforcing isolation at the
virtual network boundary. Verify that boundary independently.

The apply gate is false unless explicitly enabled in the private profile.
The play refuses a wrong guest, platform, network, or partial install
marker. It calls the pinned FreeIPA server role only if the disposable lab
guest is not configured. An already configured server is checked, not
reinstalled. Production / existing-machine mode is not enabled. Store
Directory Manager and IPA admin passwords in Vault, not inventory or logs.

Apply holds a guest-local lock under `/run/lock/magrathea-ipa-apply` from
before the marker check through installation or health verification. If an
interrupted controller leaves the directory in place, confirm no installer
is running and inspect partial state before removing the stale directory.

## Still required

- Prove bootstrap and a repeat run on an authorized disposable lab guest.
- Verify forward/reverse DNS, authentication, private test users and numeric
  identity. Add scoped synthetic identities, automount and recovery after
  coordination with TrueNAS and the regression PR.
- Complete read-only existing-server discovery and prove recovery before
  adding any existing-machine mode. No IPA version upgrade is in scope.

## Configure identities and policy after bootstrap

Run `ipa_policy.yaml` on the Ubuntu IPA client with the distribution's
`python3-ipalib` and a Kerberos ticket for the selected server. Use the
[synthetic profile](ipa-policy-example.yaml) to see the input format.
Supply real identities, memberships, sudo targets and storage paths via a
private or Vault-encrypted extra-vars file.

For the Magrathea recovery profile, use an isolated ticket cache so the
production ticket stays available.

```sh
export KRB5CCNAME="FILE:$(mktemp -d)/magrathea.ccache"
/usr/bin/kinit admin@MAGRATHEA.DEEPTHOT.ORG
ansible-playbook -i localhost, ipa_policy.yaml --check \
  --vault-id recovery@"$HOME/.config/magrathea/vault.pass" \
  -e @/path/to/ipa-magrathea.vault.yml \
  -e '{"ipa_policy_allow_id_changes": true}'
```

To apply, drop `--check` and add
`-e ipa_policy_apply_to=ipa.magrathea.deepthot.org`. The ID-change flag
lets this recovery profile align Magrathea's installer-generated admin
IDs to production. Use it only for intentional renumbering. Existing
file ownership is outside this play. Repeat the check after apply and
expect zero changes. New users need fresh passwords set by an IPA
administrator before signing in. Destroy the isolated ticket when done.

Run policy applies from one designated controller account. The helper
serializes comparison, apply and verification on that controller.

The play adds required memberships, leaves undeclared records in place,
and converges declared policy fields. If the Docker sudo rule has an
empty host list it will have no new host assignments. Assign actual
hosts after enrollment. Set the lab DNS name and exports for automount
before testing the mounts. A lab subordinate CA has a new signing key.
The play checks for the expected built-in certificate profiles.

Legacy acceptance is a separate run. Record the existing package and
policy state, use the platform's normal package update play, then compare
the production profile with ID renumbering disabled. Review policy drift
before applying, including any stronger settings already in place.
Verify package currency, UID/GID and memberships, effective login and
sudo rights, automount, certificate issuance, and a second no-change
policy run. Keep additional approved legacy records and memberships.

## Capture existing policy and check for drift

Run these commands from the reviewed exporter checkout on an IPA client with
`python3-ipalib`, `jq`, and Ansible. Supply the server and realm from your
controller configuration. The exporter requires the realm's built-in IPA
administrator and checks the caller through IPA. A realm with customized
directory access controls may still hide policy from that account.
[Track acceptance in issue #87](https://github.com/denebeim/mostly-harmless/issues/87).

```bash
(
  set -eu
  umask 077
  capture_dir=$(mktemp -d "$HOME/ipa-policy.XXXXXXXX")
  export KRB5CCNAME="FILE:$capture_dir/krb5cc"
  trap 'kdestroy 2>/dev/null || true' EXIT

  read -r -p 'IPA server FQDN: ' server
  read -r -p 'Kerberos realm: ' realm
  ca_file=/etc/ipa/ca.crt
  test -r "$ca_file"
  kinit "admin@$realm"

  jq -n --arg server "$server" --arg realm "$realm" --arg ca_file "$ca_file" \
    '{server: $server, realm: $realm, ca_file: $ca_file}' >"$capture_dir/connection.json"
  if ! /usr/bin/python3 scripts/ipa_policy.py export "$capture_dir/policy.json" \
      <"$capture_dir/connection.json" 2>"$capture_dir/export-review.txt"; then
    cat "$capture_dir/export-review.txt" >&2
    exit 1
  fi

  cat "$capture_dir/export-review.txt" >&2
  ansible-playbook -i localhost, ipa_policy.yaml --check \
    -e @"$capture_dir/policy.json"
  printf 'Private capture directory: %s\n' "$capture_dir"
)
```

The helper compares the represented fields and omission notes across two
enumerations, then publishes the Ansible extra-vars JSON as a new owner-only
file. Changes to values outside the represented fields may be invisible.
A failed search, missing numeric ID, template delimiter, or observed change
aborts the capture.
The controller lock serializes its own export and apply operations. External
IPA writers can still change data between reads, so capture during a quiet
period. The separate playbook check should say `0 IPA changes` with numeric
ID changes disabled. The Ansible check is additive. To detect later additions
to represented memberships and records, use the built-in administrator
ticket to compare a fresh enumeration with the saved baseline.

```bash
/usr/bin/python3 scripts/ipa_policy.py verify-export < /path/to/policy.json
```

The export includes the schema's user identity fields and UID/GID, POSIX and
non-POSIX groups and direct memberships, representable enabled rules, global
password and Kerberos ticket settings, automount locations, maps and unique
keys, certificate profile references, and subordinate CA names and subjects.
IPA-managed private groups are derived from users. Review stderr for skipped
locked users, memberships pointing to omitted identities, disabled rules,
unsupported selectors, group password policies, and duplicate keys such as
multiple `/-` entries in one map. The export marks users without required
creation names as existing-only. Review authentication warnings and arrange
factor enrollment separately before using the profile to rebuild access.

Coverage excludes account credentials, SSH keys, OTP and passkey enrollment,
stage and preserved users, IPA roles and permissions, hosts and services as
objects, HBAC service definitions, and certificate profile contents, issued
certificates and CA keys. Commands, sudo options and mount text are policy
data and can contain arbitrary strings. The exporter screens recognizable inline credentials before writing a private
file. Review commands, options, mount text, and identity fields for sensitive
data before storing the profile with Ansible Vault. Keep the private capture
and its diagnostics out of Git.

This check establishes a baseline for represented fields on this server.
Review omissions before adopting the profile. Use the realm's native backup
procedure for recovery evidence and follow the existing production rollout
approval and snapshot requirements before any changes.
