# Deepthot landing page

Open `index.html` for the first draft. It has links to DeepThot Stuff and Mostly Harmless and needs no build step. It is intended for the existing nginx host.

For deployment, install the file under a dedicated nginx document root. Update only the apex site's root handler after reviewing the current redirect and location rules. Validate the nginx configuration and test the proposed vhost before reloading it. Keep the previous vhost configuration available for rollback.
