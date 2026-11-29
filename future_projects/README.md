# Future Projects

Entries drafted by OpenAI Codex from Joy’s plans and approved by Joy for this list.

## Finish Eddie, then prove the rebuild

Finish Eddie with LibreChat, Ollama and Hermes using the current FreeIPA setup. Record an acceptance check for each service and what data and configuration the rebuild must preserve. Once the working setup is documented, use it to plan a from-scratch rebuild.

## Portable Linux and Ansible

Extract reusable Linux setup into its own repository that someone can use without joining FreeIPA or recreating Deepthot.

## Inherited PC

Inventory the hardware and see what it can usefully do before assigning it a job.

## Storage and media

Bring the existing FreeNAS, Plex and Arr configurations under manageable, backed-up configuration.

## Network services and HTTPS

Document existing Traefik 3 and HTTPS, the external Cloudflare zone, and local DNS/DHCP. Assess where BIND belongs after checking the current Pi-hole setup. Keep Kubernetes as a later project.

### Evaluate ISC Stork

Try Stork for Kea lease and pool visibility and read-only BIND9 zone inspection. Before enabling Kea edits, decide how reservations and subnet changes made in the GUI would be preserved when Ansible next runs. See [ISC Stork](https://www.isc.org/stork/).

## Windows and network homes

Work out how Windows machines should use network homes and decide how much machine management belongs in the same project.

## WireGuard

Make it easier to set up and maintain remote access for the people who use it.

## Monitoring

Add Prometheus and a dashboard for the status of services and machines around Deepthot.

## Local automation and voice

Explore home automation with local voice control.

## MikroTik configuration

Capture and manage MikroTik configuration in a separate private local repository. Consider a private local GitLab later.

## Mastodon and Fediverse identity

Start with the existing Mastodon setup. Explore identity suffixes as a follow-up.

## Blogger themes

Build the selector in Blogger first, with an option to choose a theme at random. Keep the page content portable and leave the calendar, archive and widgets to the host site. Each theme starts with a reference image of Joy sitting in a chair welcoming visitors. Use that image to guide the whole page. Candidates are Heart of Gold interiors (exact list pending the Gemini transcript), a 1930s gentlemen's club based on the existing Deepthot picture, and simple line drawings under the working name “Joy’s Best.”

## Deepthot blog

Draft the first post and use the blog to write up finished milestones and the decisions that made them work.

[Pill Box](pillstand.md) has its own project entry.
