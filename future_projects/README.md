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

## Home directories across machines

I'd like my home directory to feel like home whichever machine I'm on. The visible home should bring together the machine's local home and my home on the SAN. I also want explicit paths, either below home or alongside it, where I can say “put this on the local disk” or “put this in the system home on the SAN” and know which one I got.

Downloads probably belong on the local side by default. Downloads consume god knows how much space. Work out how to make that predictable and how to move something worth keeping into the shared home. Also look at what happens when the SAN is offline, when both sides have a file with the same name, and what gets backed up. Find out how Windows can use the network home and whether its machine management belongs in the same project.

Study the options and report back before choosing a design.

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
