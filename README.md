# Mostly Harmless

Mostly Harmless is how I keep track of what makes Deepthot work and how to put it back together when something goes sideways. If you’re wondering where to start, here’s what the playbooks do. The [controller guide](CONTROLLER.md) covers setup and how to run them.

For installation and deployment, start with the [Deepthot installation guide](docs/deepthot-install.md).

Future work lives in the [Mostly Harmless roadmap](https://github.com/users/denebeim/projects/2).
Start or resume a task from its issue URL using the [worker protocol](AGENTS.md).
The [authoritative decision record](https://github.com/denebeim/mostly-harmless/blob/work-log/docs/decisions.md) explains current choices and explicit reversals.

## Machines and services

| Playbook | What it does |
| --- | --- |
| [`eddie.yaml`](eddie.yaml) | Configures Eddie’s VM, GPU, Ollama and Hermes, then reconciles LibreChat. |
| [`mastodon.yaml`](mastodon.yaml) | Provisions the Mastodon VM foundation with Ubuntu, FreeIPA and Docker; application and storage setup are separate. |
| [`mailcow.yaml`](mailcow.yaml) | Provisions the Mailcow VM, Docker stack, `certbot-dns-cloudflare` TLS, Cloudflare DNS, and router NAT rules. |
| [`golden_images.yaml`](golden_images.yaml) | Installs a monthly job on Eddie to maintain the golden images used to create new VMs on Heart of Gold. |
| [`truenas_storage.yaml`](truenas_storage.yaml) | Plans or applies the isolated TrueNAS pool, NFS homes export, and iSCSI target from a lab profile. |
| [`truenas_nfs.yaml`](truenas_nfs.yaml) | Captures and checks existing TrueNAS NFS policy, or plans and applies an isolated lab reproduction. |
| [`pbs_service.yaml`](pbs_service.yaml) | Plans or reconciles a pinned Proxmox Backup Server datastore on independent block storage. |
| [`services.yaml`](services.yaml) | Configures the Services VM, BIND9 DNS, Kea DHCP and Authentik. |
| [`authentik.yaml`](authentik.yaml) | Deploys the Authentik identity service on its inventory target. |
| [`librechat.yaml`](librechat.yaml) | Reconciles the LibreChat service on Eddie according to its VM tag. |
| [`librechat-authentik.yaml`](librechat-authentik.yaml) | Manages Eddie’s LibreChat OpenID Connect application in Authentik. |
| [`magrathea_ipa.yaml`](magrathea_ipa.yaml) | Plans and, with explicit approval, bootstraps IPA on an already provisioned isolated Rocky 9 lab guest. |
| [`ipa_authentik_reader.yaml`](ipa_authentik_reader.yaml) | Checks or provisions the restricted [FreeIPA pilot reader](AUTHENTIK.md#freeipa-pilot-draft) from the controller. |
| [`ipa_policy.yaml`](ipa_policy.yaml) | Compares and converges selected identity, access, automount and certificate policy on an installed IPA server. |
| [`media_gateway.yaml`](media_gateway.yaml) | Configures Arr’s NFS branches, mergerfs union and LAN export for media. |
| [`ipa_media_gateway.yaml`](ipa_media_gateway.yaml) | Sets the shared IPA video automount key to Arr. |

The MergerFS role declares its NFS exposure but does not manage a host or
hypervisor firewall. Allow TCP 2049 only from the configured client networks
in the firewall policy that owns the gateway.

## Shared VM setup

| Playbook | What it does |
| --- | --- |
| [`vm.yaml`](vm.yaml) | Brings together guest provisioning, IPA enrollment, Docker and the applications selected by VM tags. |
| [`create_vm.yaml`](create_vm.yaml) | Creates or converges a declared Proxmox VM, bootstraps the guest and verifies its SSH host identity. |
| [`join_deepthot.yaml`](join_deepthot.yaml) | Enrolls declared clients or the IPA-tagged inventory group in Deepthot’s FreeIPA domain. |
| [`install_docker.yaml`](install_docker.yaml) | Reconciles Docker and its access on Docker-tagged guests. |

## AI Twiddles

| Playbook | What it does |
| --- | --- |
| [`ai-twiddles/www/deploy.yaml`](ai-twiddles/www/deploy.yaml) | Renders Deepthot’s history from Markdown and deploys the static site to nginx on DMZ and checks HTTPS and the apex redirect. |
| [`ai-twiddles/logitech-m705-chatgpt-voice/playbook.yaml`](ai-twiddles/logitech-m705-chatgpt-voice/playbook.yaml) | Sets up the Logitech M705 shortcut for ChatGPT voice on a local desktop. |
| [`ai-twiddles/logitech-m705-gemini-dictation/playbook.yaml`](ai-twiddles/logitech-m705-gemini-dictation/playbook.yaml) | Sets up the Logitech M705 shortcut for Gemini dictation on a local desktop. |

When a playbook is added, moved, removed, or changes what it does, update this index in the same change.

See [golden images and cloud-init controls](docs/golden-images.md) for the release catalogue, boot configuration, refresh policy and acceptance checks.
