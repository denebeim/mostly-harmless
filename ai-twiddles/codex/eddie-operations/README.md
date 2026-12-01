# Eddie operations experiment

A dedicated Hermes profile on Joy's laptop, with inference on Eddie's existing
local Ollama model. Laptop tools retain access to the authoritative checkout,
Ansible controller and existing SSH credentials. This is not a security boundary.
The default profile, LibreChat, mouse controls and Eddie services are preserved.
The source is an experiment, subject to CONTROLLER.md acceptance and main review.

## Install and launch

Run install.py through the shared logger. Start with:
hermes -p eddie --accept-hooks desktop --skip-build
Also wrap that launcher in the shared logger.

The installer backs up three profile files before replacement and does not change
the default profile. Use --prepare-model to create the separate local 64K model
preset. Use --select-local to choose the laptop gateway in Desktop; saved remote
connections are retained and the previous selection files are backed up. Restart
Desktop after changing the selected gateway. The installed launcher is named
Eddie Operations. JSON is valid YAML; no extra installer dependency is needed.
Paths are specific to Joy's controller. The existing desktop build is reused.

## Behavior

Terminal, file operations, delegation, memory, task planning and session search
are enabled. One local child at a time, one delegation level and bounded turns
reduce contention on the GPU. The context is 65,536 tokens: installed Hermes
requires at least 64K.

A fail-closed pre-terminal hook wraps each whole command in the shared logger,
preserving pipe failures and exit status. Other tools are not shell-captured.
Already canonical whole-shell wrappers are left alone. This relies on Hermes'
hook dispatcher and is not OS containment. Do not disable it for unlogged work.
Dangerous child commands are not automatically approved.

No cloud inference or paid fallback is configured. Automatic title upgrades and
background self-improvement forks are disabled to avoid extra inference load.
Auxiliary summaries use the local model. Project operating instructions apply.

## Acceptance and rollback

See ACCEPTANCE.md for observed results. Tool availability and greetings do not
prove maintenance competence. Interactive steering, voice and live changes need
separate observed acceptance.

Select the previous profile to return to the original experience. No running
Eddie service was changed. To restore this profile's prior files, close its
sessions and copy config.yaml, SOUL.md and log-terminal.py from the reported
backup directory; remove a newly created file if it had no predecessor. Preserve
the profile if its new conversation history is wanted.

## Deferred identity project

Joy wants Eddie's personality to remain at https://eddie regardless of the agent
underneath it. Website/endpoint rearrangement is a later project. This experiment
does not add tools to the existing LibreChat website.
