# Isolated lab acceptance and regression

Draft work package for the last two checklist items in [#59](https://github.com/denebeim/mostly-harmless/issues/59).
Prerequisites: [foundation #66](https://github.com/denebeim/mostly-harmless/pull/66), [IPA #69](https://github.com/denebeim/mostly-harmless/pull/69), [TrueNAS #67](https://github.com/denebeim/mostly-harmless/pull/67), [PBS #68](https://github.com/denebeim/mostly-harmless/pull/68).
Deepthot 1.0 covers fresh installs on an existing Proxmox host. In-place
adoption is tracked separately in [#71](https://github.com/denebeim/mostly-harmless/pull/71).

## Build and test order

Finish and verify all three isolated lab servers first: IPA, then TrueNAS,
then PBS. Enroll two disposable clients, **one Ubuntu and one Rocky**, and
record each release/template. Run login, roaming-home and isolation checks
from both clients (including writing a sentinel on each and reading it from
the other). Rebuild at least one client and repeat the cross-client checks.

## Acceptance matrix

| Case | Pass condition |
| --- | --- |
| Isolation | Authorized lab uses only declared static addresses and lab IPA DNS; no DHCP, production DNS/DHCP changes, production data, or lab routes to production |
| Identity | Two synthetic users can log in on both clean test clients (Ubuntu and Rocky); each has consistent numeric UID/GID on both clients and in storage |
| Roaming homes | Each user creates a sentinel file on one client and sees it, with expected numeric ownership and permissions, on the other |
| Negative access | Each user is denied read and write to the other's private home; an unprivileged client cannot perform unauthorized storage or PBS administration |
| Repeat run | A second apply reports no unexplained changes; synthetic data and ownership survive |
| Client replacement | Rebuild one disposable client and repeat login, home access and isolation without re-creating the users or home data |
| Restore | Verify and restore a disposable VM to a different identity, boot it and check the service; independently restore synthetic home data and verify contents, ownership, ACLs and access |
| Targeting | Supply the fresh lab targets through private profiles. Mismatched identities and unsupported existing-machine profiles are refused |
| Regression | Targeting safeguards, dependency order, capacity, wrong mount and missing recovery prerequisites are exercised negatively; success-path logs alone are not sufficient |

For each case record the app and playbook revisions, run date, expected/actual
result and a redacted evidence reference. Keep raw configuration, logs,
credentials and restore artifacts private. Teardown is separately approved.
This PR can advance only after the real lab cases pass. Successful lab
acceptance does not approve a change to existing machines.

## Magrathea release evidence

The service code in [the combined candidate](https://github.com/denebeim/mostly-harmless/pull/84)
was tested at `f0045b0`. This run reused the three independently provisioned
lab appliances and built a new Ubuntu client from the golden template.

- The FreeIPA policy helper added one synthetic group and two memberships.
  The repeat check reported zero changes. Two synthetic users authenticated
  over Kerberos on Ubuntu and Rocky with matching numeric IDs. Each user
  read the other client's sentinel from their own home. Cross-user reads
  and writes were denied.
- TrueNAS applied an export metadata change, converged on repeat, and
  reverted to the original setting. A controller archive of the two
  synthetic homes restored into a separate, unexported dataset with
  matching contents, ownership, modes and ACLs. Both cross-user denials
  held on the restored data.
- The revised PBS playbook created a disposable datastore and reported
  zero changes on repeat apply. A wrong filesystem UUID was refused.
  The previously restored VM from [the PBS backup test](https://github.com/denebeim/mostly-harmless/pull/68#issuecomment-7502982442)
  booted again and reported the same sentinel SHA-256.
- Both users authenticated on the fresh Ubuntu replacement and found the
  same two sentinels and numeric IDs. The replacement used the existing
  lab automount map. The other user's private files remained inaccessible.
- The TrueNAS storage helper refused an existing-mode profile before
  contacting a host. Existing-machine adoption remains a separate
  project. No production configuration changed.
