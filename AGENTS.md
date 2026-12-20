# Worker protocol

Start with the issue URL. The issue is the live handoff; the
[Mostly Harmless roadmap](https://github.com/users/denebeim/projects/2) shows
queue status, Git shows implementation, and comments preserve checkpoints that
matter for history. Read only the ticket, its recent comments, and linked
evidence and decisions relevant to the task. The board, an issue, or a prior
worker's note does not by itself authorize production work.

Record accepted architectural decisions in the
[authoritative decision record](https://github.com/denebeim/mostly-harmless/blob/work-log/docs/decisions.md)
on `work-log`. Link the decision from the ticket so it survives handoff.
Before assigning addresses or changing DNS or DHCP, read the
[Deepthot address plan](https://github.com/denebeim/mostly-harmless/blob/work-log/docs/decisions.md#d009--deepthot-ip-address-allocation)
and check for differences from the live controller. Read the current record
without changing the implementation checkout with:

```bash
git fetch origin work-log
git show origin/work-log:docs/decisions.md
```

## Disaster-recovery contract (D012)

Mostly Harmless is Joy's authoritative offsite source of truth for rebuilding
Deepthot from scratch, including the controller. All non-secret configuration,
automation, prerequisites, and restoration instructions needed for recovery
belong in version-controlled source. Do not leave necessary configuration
only in a conversation, a running machine, or an undocumented local file.
Actual credentials, private keys, tokens, and equivalent secret values stay
outside Git; document their expected locations, provisioning and independent
recovery without including their values. Persistent data requires its own
recoverable backup.

If the repository's visibility prevents safe retention of required
configuration, surface that conflict to Joy and recommend private access
rather than silently dropping reconstruction details. Changing visibility
requires Joy's explicit approval. This contract does not authorize production
changes or disclosure of sensitive information.

## Claim, work, hand off

1. Read the current checkpoint and comments. Verify the branch, dependent
   tickets, and actual access before assuming the last worker's permissions
   or results still hold. If another worker holds the claim, coordinate before
   changing anything. If the objective is too broad, propose a split first.
2. Claim the issue before edits: put your name and UTC time in its checkpoint,
   move its existing card to **In progress**, and re-read the claim before
   writing. The claim is a coordination signal, not a lock; stop if there is
   a competing claim. Reuse the existing card. If you cannot update the
   board, record that in the issue and do not create a replacement card or
   board. If you cannot claim the issue, stop at read-only inspection.
3. Use a scoped branch and isolated checkout. Persist a checkpoint to the
   issue before significant production operations, immediately after verifying
   their results, after each meaningful implementation increment, and before
   pausing or handing off. A local edit or conversation summary is not
   persistent. Include the target, scope, recovery boundary, verified state,
   exact revisions, evidence links, outstanding checks and one next action.
   Label proposals and unverified state as such. Keep evidence useful and
   omit credentials and other secret values from Git, issues and comments.
   Do not treat non-secret configuration as inherently secret: see D012.
4. On pause, interruption, or handoff, replace the one **Current checkpoint**
   with UTC, claim status, verified state, active work, branch/commit/PR,
   blocker (or none), evidence links and one concrete next action. Preserve
   consequential milestones in comments. Release the claim and move the
   card to the matching status. A waiting ticket is not still In progress.
5. Keep `WORKLOG.md` and `docs/decisions.md` synchronized on the `work-log`
   branch: fetch and fast-forward or reconcile with `origin/work-log` before
   editing either file, then push promptly after each update (D011). If a
   concurrent update prevents a fast-forward, fetch and reconcile before
   retrying. Never force-push. Until #76 verifies the board cutover, keep the
   existing `work-log` practice and link any needed entries. After cutover,
   the ticket and its evidence links must be sufficient to resume without
   scanning WORKLOG.

## Board statuses

| Status | Meaning |
| --- | --- |
| Backlog | Not yet selected or scoped for execution |
| Ready | Scoped, prerequisites met, and unclaimed |
| In progress | Claimed and actively being worked |
| Blocked | A named dependency, access problem, or decision prevents the next action |
| Acceptance | Implementation is ready for the named tests or owner review |
| Done | Acceptance criteria are evidenced, including integration if required |

## Architectural and operational states

Use these terms consistently. They describe evidence and acceptance, not
additional project board statuses.

| State | Meaning |
| --- | --- |
| Proposed | Suggested but not yet accepted |
| Accepted | Architectural choice approved by Joy |
| Implemented | Represented in the relevant code or configuration |
| Deployed | Applied to the target environment |
| Verified | Demonstrated to satisfy the relevant acceptance criteria, with scope, target, and evidence recorded |

An accepted decision does not authorize deployment. Repository inspection,
syntax checks, and unit tests do not establish deployed or verified production
state.

## Safety and review

Read [CONTROLLER.md](CONTROLLER.md) and the
[authoritative decision record](https://github.com/denebeim/mostly-harmless/blob/work-log/docs/decisions.md)
for the affected subsystem. Reference existing decisions and surface any
inconsistency with the authoritative record before acting. Authorized manual
production repairs are legitimate. When they change intended configuration,
record what changed, why, what was verified, the owning automation, and the
issue tracking reconciliation. An incident may be operationally resolved while
repository reconciliation remains outstanding. Do not expand scope or alter
production without explicit approval, or merge automatically. Show Joy the
diff before merging.
Docs-only PRs may target `main` directly for review. Functional Magrathea
changes use separate IPA, TrueNAS and PBS acceptance branches, then one
combined update to `main` after integrated regression and explicit approval.
Production rollout remains separate and requires verified backups, a
pre-change snapshot, and explicit approval. Remove that snapshot only after
the rollout and verification finish successfully.
