# Mostly Harmless roadmap setup

Use the existing [Mostly Harmless roadmap](https://github.com/users/denebeim/projects/2)
under `denebeim`, project number 2. Track rollout and the current worker in
[#76](https://github.com/denebeim/mostly-harmless/issues/76). Do not create a
second project or publish the board to solve an access problem.

## Inspect first

Use an authenticated GitHub session with permission to edit the project. The
repository connector and a local CLI login are separate. These are read-only:

```sh
gh project view 2 --owner denebeim --format json
gh project field-list 2 --owner denebeim --format json
gh project item-list 2 --owner denebeim --limit 200 --format json
```

Check project identity, all views, Status options, current card assignments
and automations before editing. If the item limit is reached, paginate before
assuming anything is absent. Do not put private board export data into Git.

## Configure in place

- Reuse the current Status field. Preserve existing option assignments, map
  legacy names intentionally, and add missing options. Do not delete or
  replace the field. If an existing option cannot be mapped unambiguously,
  stop before changing cards that use it.
- Reuse a Kanban view or add a board view to the existing project. Group
  by Status and show, in order: Backlog, Ready, In progress, Blocked,
  Acceptance, Done. Leave unrelated views and automations alone.
- Reconcile against current issue/PR state and evidence, not labels guessed
  from titles. Match by linked issue or PR URL rather than by title. Reuse
  cards (including existing PR cards); do not add both an issue and its
  implementation PR as new cards for the same work package. Preserve old
  cards and history. Link the PR in the canonical issue when both exist.
- Start with #76 and existing Magrathea packages. Check other open items for
  existing cards, but don't reprioritize unrelated work on inference. If a
  package lacks an issue but has a PR, use that existing PR for this pass;
  don't create a parallel ticket as part of migration.

## Cutover check

Ask a fresh worker with no chat context to start from one migrated ticket
URL and identify its goal, last verified result, evidence and next action
without scanning WORKLOG. Confirm that the board shows the same state and
that the issue template is visible on the default branch after owner review.
Record the outcome in #76. Until then leave the current WORKLOG requirements
and history intact.
