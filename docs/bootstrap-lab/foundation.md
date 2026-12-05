# Bootstrap foundation: discovery and variable contract

Draft work package for checkpoints 1 and 2 of [#59](https://github.com/denebeim/mostly-harmless/issues/59).
This documents the contract and the discovery worksheet. It is not the private
inventory and does not report live discovery, lab allocation, or a successful run.

## Read-only discovery

For each service, record observed date, version, stable VM and guest identity,
network attachments and routes, dependencies, storage ownership, free capacity,
backup coverage and a tested recovery route. Compare observations against the
owning role and mark each field as observed, missing, or deliberately unmanaged.
Keep raw output, real inventory and credentials outside this public repository.

| Service | Service-specific discovery |
| --- | --- |
| IPA | Server roles, realm and DNS ownership, UID/GID ranges, automount maps, replicas and recovery material |
| TrueNAS | Boot and data layout, pools/datasets, disk passthrough, mount/export policy, ownership/ACLs, config export and key recovery |
| PBS | Datastore backing, mount and identity, storage access, users/ACLs, client trust, verify/prune/GC policies and independent recovery |

## Variable-file contract

The same service entrypoints must load either the lab profile or the
existing-machine profile. Version-controlled examples use synthetic values and
secret references only. Actual values come from private variable files.
Implementers should agree field names and types before authoring the roles:

| Group | Required inputs and decisions |
| --- | --- |
| Selection | Explicit profile and action (`lab/create` or `existing/configure`); service, VM identity and independent guest identity |
| Network | Explicit bridge/VLAN, addresses/prefixes, route or explicit no gateway, resolvers, domain/realm; never inherit production defaults in lab |
| Storage | Explicit disk/backing, dataset or datastore, ownership, capacity and recovery coverage; distinguish boot, data and passthrough |
| Service | Version constraints, DNS authority, dependency endpoints, policy, secret references and verification probes |
| Recovery | Backup destinations and coverage, snapshot feasibility, evidence location and service-specific restore procedure |

The read-only controller preflight should render target, action, network,
storage, dependencies and recovery expectations with no secrets. Reject missing
or ambiguous profiles, duplicate addresses/identities, lab reachability to
production, insufficient capacity, and inventory/observed identity mismatch.
Existing mode must never create, clone or reconfigure VM hardware implicitly.
Do not use a generic provisioning entrypoint that boots immediately or inherits
production networking before the explicit plan has been validated.

## Exit gate

- [ ] Authorized read-only inventory and gap analysis, with private evidence.
- [ ] Validated lab and existing-machine variable examples and fail-closed preflight tests.
- [ ] Isolated static lab, no DHCP, IPA authoritative only inside the lab. No production BIND/Kea ownership change.
- [ ] Owner review of target plans before any allocation or mutation.

The next work packages are IPA, TrueNAS and PBS. Lab acceptance is separate;
production application is downstream of successful lab acceptance and explicit
owner approval.
