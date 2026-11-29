# Deepthot landing page

Open `index.html` for the first draft. It has links to DeepThot Stuff and Mostly Harmless and needs no build step.

Serve the landing page from `https://www.deepthot.org/` in a dedicated nginx virtual host and document root. Keep the redirect from `https://deepthot.org/` to `https://mastodon.deepthot.org/`.

Before publishing, confirm the edge routes the `www` hostname to nginx and that the certificate covers it. Validate the nginx configuration before reloading. Then check that `www` returns the landing page and that the apex still redirects to Mastodon. Keep the previous configuration available for rollback.
