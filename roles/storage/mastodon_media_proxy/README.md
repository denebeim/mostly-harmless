# Mastodon media gateway

Use only after provisioning a separate TrueNAS bucket reader. The systemd
service uses a separate read-only credential via LoadCredential, binds port
8081 on the declared LAN address, and accepts requests only from the DMZ IP.
It will sign only object GET/HEAD and internal object ACL GET on one fixed
bucket. A caller cannot request an arbitrary S3 endpoint, query string, bucket
listing or mutation. The proxy serves an object only if its stored ACL grants
READ or FULL_CONTROL to AllUsers. Private or missing objects return 404.

Supply variables:
- mastodon_media_proxy_endpoint (private S3 URL without trailing slash)
- mastodon_media_proxy_bucket
- mastodon_media_proxy_region
- mastodon_media_proxy_dmz_address
- mastodon_media_proxy_bind_address
- mastodon_media_proxy_s3_address
- mastodon_media_proxy_credentials_file (controller reader key JSON)

Apply to the Mastodon host with elevated privileges. The application's
S3_ALIAS_HOST should match the media-only ingress hostname. Do not use the
application's write key in the proxy. The TrueNAS S3 listener is private.

The corresponding ingress role is applied to DMZ. It adds exactly one route
and one DNS-only Cloudflare alias after refusing any conflict. Provide
mastodon_media_traefik_config, mastodon_media_public_host, mastodon_media_backend,
mastodon_media_dns_zone, mastodon_media_dns_target and
mastodon_media_cloudflare_token_path. The local DNS role takes
mastodon_media_lan_zone_file, mastodon_media_dns_zone,
mastodon_media_public_host and mastodon_media_proxy_dmz_address and is applied
to the existing BIND host, not the DMZ. Production values belong in private
inventory. Route and zone edits create timestamped rollback files. If rolling
back restore only these changes, advance the SOA serial and reload; remove the
new DNS record only after verifying that it matches the expected alias.
