# Deepthot landing page

Open `index.html` for the landing-page preview. Edit “How we got here” in [`content/history.md`](content/history.md). The playbook renders that document into `history.html` using [the page template](templates/history.html.j2). Real Time uses the same April 1, 2020 epoch as Blogger. The calendar preference is stored per hostname. Full-size artwork lives in Joy’s `~/Pictures/Deepthot`. The `images/` directory holds the reduced WebP files served by the site.

Run the playbook from the repository root on the controller. The DMZ host needs Docker Compose and the existing Traefik `proxy` network. The controller needs the `community.docker` collection from the repository requirements. Traefik's existing TLS certificate must cover `www.deepthot.org`.

```sh
python3 scripts/log-session.py .venv/bin/ansible-playbook \
  -i dmz.local.deepthot.org, -u ansible ai-twiddles/www/deploy.yaml
```

The playbook renders the history Markdown on the controller, copies the public assets, reconciles the nginx container, and checks both the landing page and history page over HTTPS. Nginx serves the rendered output directly.

The apex must still redirect to `https://mastodon.deepthot.org/`. To remove the `www` route and stop its nginx container, run `sudo -n docker compose down` from the deployment directory on DMZ.
