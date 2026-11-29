# Deepthot landing page

Open `index.html` for the local preview. The site has no build step. Real Time uses the same April 1, 2020 epoch as Blogger. The calendar preference is stored per hostname. Full-size artwork lives in Joy’s `~/Pictures/Deepthot`. The `images/` directory holds the reduced WebP files served by the site.

Run these commands from `ai-twiddles/www` on the controller to install the site on the DMZ Traefik host. Traefik's existing TLS certificate must cover `www.deepthot.org`.

```sh
target=ansible@dmz.local.deepthot.org
root=/home/ansible/deployments/deepthot-www
ssh "$target" "mkdir -p '$root/site'"
rsync -a index.html history.html landing.css landing.js images "$target:$root/site/"
rsync -a compose.yaml "$target:$root/compose.yaml"
ssh "$target" "cd '$root' && sudo -n docker compose run --rm --no-deps www nginx -t && sudo -n docker compose up -d"
curl -fsS https://www.deepthot.org/ >/dev/null
curl -fsSI https://deepthot.org/
```

The apex must still redirect to `https://mastodon.deepthot.org/`. To remove the `www` route and stop its nginx container, run `sudo -n docker compose down` from the deployment directory on DMZ.
