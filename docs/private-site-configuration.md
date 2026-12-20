# Site configuration and recovery (migration #127)

Mostly Harmless remains public reusable implementation. Private environment-specific configuration lives in the `pii/` Git submodule; real credentials are not committed to either repository. The managed host inventory is a candidate baseline. Migration is incomplete. Do not use it as a production configuration yet.

## Authorized checkout

Authenticate to GitHub with authorized private-repository read access using your existing controller credential mechanism, then:

```sh
git clone --recurse-submodules https://github.com/denebeim/mostly-harmless.git
cd mostly-harmless
git submodule sync --recursive
git submodule update --init --recursive
```

After every parent checkout or pull, run `git submodule update --init --recursive` (or set the local `submodule.recurse` setting to true and verify the pin). Do not use `git submodule update --remote` for deployment. The parent gitlink is the version authority, not the private repository's current branch HEAD.

To check the actual private checkout matches the parent:

```sh
expected=$(git rev-parse HEAD:pii)
actual=$(git -C pii rev-parse HEAD)
test "$expected" = "$actual"
```

Public contributors need not access the submodule. Public CI should use synthetic fixtures, never real private configuration. Run `python3 scripts/check_private_checkout.py` from a checked-out parent repository to verify the committed gitlink, initialized private checkout, matching revision and clean Git state. The Services playbook and BIND role also run `scripts/check_site_hosts.py`.
Other entry points still need migration. Do not use limits, task selection
or start-at-task to skip preflight checks.

## Managed host candidate

The single source for the shared BIND and Kea host list is
`pii/network/hosts.csv`. The header is
`name,ip,mac,in_etc_hosts,zone_group`. Use unique host labels and IPv4
addresses, an optional unique colon-separated MAC, a lowercase boolean
and a group label. For example, `sample,192.0.2.1,,false,lab`.

Store the short label once. The Services play derives the local domain
from `site_local_label` and `site_parent_domain` in
`pii/network/domains.json`. Both resolver configuration and DHCP option
119 list the local domain first and the parent second. Search lists
cannot guarantee local-only behavior if a local record disappears.
A routing-only domain does not append a suffix to a short name.

The two IPv4 networks in `pii/network/subnets.json` use /24 prefixes.
Each entry in `site_networks` supplies a subnet and inclusive pool
offsets. The LAN gateway references a label in the host inventory.
The IoT gateway uses a host offset. The Services address comes from
the same inventory for provisioning, DNS and NTP. The reverse zones
and file paths are derived from the subnet prefixes. Synthetic test
inputs are in `tests/test_site_hosts.py`.

The private review note `migration/hosts.md` blocks deployment pending
network acceptance. Archive it only after reviewing the proposed
resolver and DHCP changes in a separate private revision.

## Migration rules

- Inventory and reconcile source literals against deployed state; do not invent or automatically overwrite conflicting values.
- Define each logical site value once in the private model; derive dependent DNS records, inventory, machine definitions, DHCP records, and app configuration instead of reproducing literals.
- Commit private configuration changes first and push the private revision. Then update and stage the parent gitlink. Review both diffs separately; no sensitive values in public PRs or output.
- Keep public schemas, reusable roles, and non-production examples synthetic. Retain private operational notes and externally managed secret prerequisites in their proper locations.
- Validate equivalent rendered configuration, failure on missing private inputs, fresh recursive checkout, and repeatability before accepting each subsystem. Do not deploy during migration without separate authorization.
- Moving values out of the current tree does not erase old public history. Audit and agree on any history remediation separately.

All unrelated implementation is held pending owner acceptance of #127.