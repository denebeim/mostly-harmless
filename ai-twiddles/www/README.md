# Deepthot landing page

Open `index.html` for the local preview. The site has no build step. Real Time uses the same April 1, 2020 epoch as Blogger. The calendar preference is stored per hostname. Full-size artwork lives in Joy’s `~/Pictures/Deepthot`. The `images/` directory holds the reduced WebP files served by the site.

Run the playbook from the repository root on the controller. The DMZ host needs Docker Compose and the existing Traefik `proxy` network. The controller needs the `community.docker` collection from the repository requirements. Traefik's existing TLS certificate must cover `www.deepthot.org`.

```sh
python3 scripts/log-session.py ansible-playbook \
  -i dmz.local.deepthot.org, -u ansible ai-twiddles/www/deploy.yaml
```

The playbook copies the public files, reconciles the nginx container, and checks both the landing page and history page over HTTPS. There’s no build step on the controller or the server.

The apex must still redirect to `https://mastodon.deepthot.org/`. To remove the `www` route and stop its nginx container, run `sudo -n docker compose down` from the deployment directory on DMZ.
