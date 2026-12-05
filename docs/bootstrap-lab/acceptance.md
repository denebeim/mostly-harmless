# Isolated lab acceptance and regression

Draft work package for the last two checklist items in [#59](https://github.com/denebeim/mostly-harmless/issues/59).
Prerequisites: [foundation #66](https://github.com/denebeim/mostly-harmless/pull/66), [IPA #69](https://github.com/denebeim/mostly-harmless/pull/69), [TrueNAS #67](https://github.com/denebeim/mostly-harmless/pull/67), [PBS #68](https://github.com/denebeim/mostly-harmless/pull/68).
No allocation or test result is claimed here.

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
| Retargeting | Render both profiles with identical playbook revisions and only variable files changed; existing action is in-place, and mismatched identities or a request to create a guest are refused |
| Regression | Targeting safeguards, dependency order, capacity, wrong mount and missing recovery prerequisites are exercised negatively; success-path logs alone are not sufficient |

For each case record the app and playbook revisions, run date, expected/actual
result and a redacted evidence reference. Keep raw configuration, logs,
credentials and restore artifacts private. Teardown is separately approved.
This PR can advance only after the real lab cases pass. Successful lab
acceptance does not approve a change to existing machines.
