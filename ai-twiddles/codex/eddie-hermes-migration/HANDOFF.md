# Eddie frontend migration — parked project

Issue: https://github.com/denebeim/mostly-harmless/issues/52
Branch: codex/52-eddie-hermes-migration
Owner: Joy. Author of this handoff: OpenAI Codex.
Status: roadmap only, parked at Joy's request on December 1, 2026.
No timed reminder or automatic implementation requested. No implementation or live
service change has been made. Resume after the separate Hermes research drive.

## Requested outcome

Replace Eddie's LibreChat frontend with Hermes, retaining the existing Eddie
address and Authentik household login eligibility. Proxmox tags control optional
frontends; removing librechat and reconciling removes containers/configuration,
while preserving recovery data. Add equivalent Hermes web present/absent behavior.
Do not stop core Ollama/Hermes inference or the ongoing research session merely
because a frontend tag is absent.

Support local operation, Linux desktop application, Eddie-hosted browser with
an explicitly authorized client-machine worker, Deepthot-only browser access,
CLI, TUI and GUI. Linux first, Windows if supported. Offer installation/setup
from the web page. A browser alone does not grant access to the client machine.

Use the established Deepthot landing-page theme settings and assets. Preserve
Eddie's personality regardless of runtime. Do not invent a separate visual
identity or imply unimplemented local-machine access.

## Findings to carry forward

- roles/librechat/tasks/main.yml and absent.yml already reconcile the live
  librechat Proxmox tag. Eddie preserves that tag in its VM declaration.
  Removing the tag alone does not run Ansible; convergence is required.
- The existing absent path removes containers, networks and rendered service
  config while retaining volumes and recovery secrets/certificates.
- roles/hermes currently configures a core container and local inference
  profile, not a household web frontend. Its existing data must be preserved.
- Current official Hermes documentation describes bundled self-hosted OIDC
  support, including Authentik, using a public PKCE client. Verify support in
  the pinned installed image rather than configuring current docs blindly.
  Webapp shares the dashboard sign-in providers but is a distinct listener.
- Important authentication distinction: admitting a household identity is not
  proof of per-person chat/file/tool isolation. Documentation warns that anyone
  the provider admits can receive full backend access. Establish the intended
  household access model and test it before switching the existing URL.
- Multiple gateways in a UI are not proof of automatic cross-host delegation.
  Browser-to-laptop worker consent/routing must be separately implemented/tested.
- The GPU is an 8 GB K5200 using Vulkan; start with one active local worker.
- Windows may use a native supported Hermes package or a documented WSL route,
  depending on version/OS. Verify release support and artifacts. Standard
  Ansible Windows management is controller-driven over WinRM/PSRP or SSH;
  do not presume a permanent Ansible agent is required.

Sources to verify on resume:
https://hermes-agent.nousresearch.com/docs/user-guide/features/web-dashboard
https://hermes-agent.nousresearch.com/docs/user-guide/docker
https://hermes-agent.nousresearch.com/docs/user-guide/desktop

## Next implementation steps

1. Inspect current main, the owning roles, live nonsecret version/capability
   evidence, Authentik app policy and the landing-page theme contract.
2. Choose a separate Hermes-web tag and collision-safe migration ordering.
   Require explicit valid SSO/HTTPS inputs before removing the working frontend.
3. Add role-level present/absent reconciliation without deleting persistent
   chats, profiles, research files or the core agent service. Preserve rollback.
4. Preserve Authentik household eligibility, validate PKCE/callbacks and test
   allow/deny, logout, WebSocket authorization and account/session boundaries.
5. Implement Linux client setup and a truthful browser/native support matrix.
   Use a consented local gateway for client-machine tools; Deepthot-only sessions
   do not receive those capabilities.
6. Provide reviewed download/setup links and verified installers; never run
   an unpinned remote install script automatically. Validate Windows artifacts,
   elevation requirements and transport before adding Windows automation.
7. Apply landing-page theme settings to the entry/install experience and
   investigate supported Hermes UI theming without brittle upstream patching.
8. Validate syntax, template rendering, first install, repeat convergence,
   tag removal, second absent run, re-enable with retained data and rollback.
9. Prepare the acceptance PR with implemented versus untested behavior explicit.
   Joy owns both merge stages and approves any live cutover.

No deployment, package installation, identity change, tag change, model download,
cloud-helper call or Windows configuration is authorized by this parked handoff.
