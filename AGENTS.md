# Worker protocol

Start with the issue URL. The issue is the live handoff; the
[Mostly Harmless roadmap](https://github.com/users/denebeim/projects/2) shows
queue status, Git shows implementation, and comments preserve checkpoints that
matter for history. Read only the ticket, its recent comments, and linked
evidence and decisions relevant to the task. The board, an issue, or a prior
worker's note does not by itself authorize production work.

Record accepted architectural decisions in [docs/decisions.md](docs/decisions.md)
as part of the change. Link the decision from the ticket so it survives handoff.
Before assigning addresses or changing DNS or DHCP, read the
[Deepthot address plan](docs/decisions.md#d009--deepthot-ip-address-allocation)
and check for differences from the live controller.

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
3. Use a scoped branch and isolated checkout. Checkpoint the intended target,
   scope and recovery boundary before significant operations; after each,
   record verified results, exact revisions and outstanding checks. Label
   proposals and unverified state as such. Keep evidence useful but redacted;
   no credentials or private configuration in Git, issues, or comments.
4. On pause, interruption, or handoff, replace the one **Current checkpoint**
   with UTC, claim status, verified state, active work, branch/commit/PR,
   blocker (or none), evidence links and one concrete next action. Preserve
   consequential milestones in comments. Release the claim and move the
   card to the matching status. A waiting ticket is not still In progress.
5. Keep `WORKLOG.md` and `docs/decisions.md` synchronized on the `work-log`
   branch: pull/merge from `origin/work-log` before editing either file and
   push to `origin/work-log` immediately after updating (D011). Until #76
   verifies the board cutover, keep the existing `work-log` practice and link
   any needed entries. After cutover, the ticket and its evidence links must be
   sufficient to resume without scanning WORKLOG.

## Board statuses

| Status | Meaning |
| --- | --- |
| Backlog | Not yet selected or scoped for execution |
| Ready | Scoped, prerequisites met, and unclaimed |
| In progress | Claimed and actively being worked |
| Blocked | A named dependency, access problem, or decision prevents the next action |
| Acceptance | Implementation is ready for the named tests or owner review |
| Done | Acceptance criteria are evidenced, including integration if required |

## Safety and review

Read [CONTROLLER.md](CONTROLLER.md) and the [decision record](docs/decisions.md)
(from the synchronized `work-log` branch) for the affected subsystem. Reference
existing decisions and surface any inconsistency with `docs/decisions.md`
before acting. Do not expand scope, alter production without
explicit approval, or merge automatically. Show Joy the diff before merging.
Docs-only PRs may target `main` directly for review. Functional Magrathea
changes use separate IPA, TrueNAS and PBS acceptance branches, then one
combined update to `main` after integrated regression and explicit approval.
Production rollout remains separate and requires verified backups, a
pre-change snapshot, and explicit approval. Remove that snapshot only after
the rollout and verification finish successfully.
