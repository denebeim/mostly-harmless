# Site configuration and recovery (migration #127)

Mostly Harmless remains public reusable implementation. Private environment-specific configuration lives in the `pii/` Git submodule; real credentials are not committed to either repository. This initial submodule contains only scaffolding; migration is incomplete. Do not use it as a production configuration yet.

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

Public contributors need not access the submodule. Public CI should use synthetic fixtures, never real private configuration. Run `python3 scripts/check_private_checkout.py` from a checked-out parent repository to verify the committed gitlink, initialized private checkout, matching revision and clean Git state. The standalone check has offline synthetic Git fixture tests; it is not yet integrated with production entry points and does not validate site model semantics. Before production, integrate fail-closed checks for Git state and the canonical configuration schema.

## Migration rules

- Inventory and reconcile source literals against deployed state; do not invent or automatically overwrite conflicting values.
- Define each logical site value once in the private model; derive dependent DNS records, inventory, machine definitions, DHCP records, and app configuration instead of reproducing literals.
- Commit private configuration changes first and push the private revision. Then update and stage the parent gitlink. Review both diffs separately; no sensitive values in public PRs or output.
- Keep public schemas, reusable roles, and non-production examples synthetic. Retain private operational notes and externally managed secret prerequisites in their proper locations.
- Validate equivalent rendered configuration, failure on missing private inputs, fresh recursive checkout, and repeatability before accepting each subsystem. Do not deploy during migration without separate authorization.
- Moving values out of the current tree does not erase old public history. Audit and agree on any history remediation separately.

All unrelated implementation is held pending owner acceptance of #127.