# TrueNAS native S3

Include this controller-side role from a consuming application playbook. It
requires TrueNAS 27 with a functioning Proxmox guest agent and verifies the
appliance hostname. It creates only missing resources, does not modify existing
buckets, and refuses to change a listener already in use. Credentials are
written once to a 0600 controller file outside the repository. Never add this
file to git or read it into a logged task. Use `--check` to plan.

Supply a site-specific `truenas_s3_profile` from the existing private inventory:

```yaml
truenas_s3_profile:
  proxmox_host: <hypervisor-fqdn>
  vmid: <truenas-vmid>
  hostname: <appliance-hostname>
  listener:
    address: <private-static-address>
    port: 9000
    tls: true
  certificate: <matching-certificate-id>
  region: us-east-1
  bucket:
    name: <app-media>
    dataset: <pool/app-media>
    owner: <app-service-account>
    layout: BUCKET
    object_ownership: BUCKET_OWNER_PREFERRED
    permissions_model: S3
    grants: []
  credentials_file: <absolute-private-controller-path>
```

Certificate can be null with a plaintext trusted storage-network listener
(`tls: false`); do not expose plaintext publicly. The credential JSON contains
the generated `access_key` and one-time `secret`. A bucket accepting a
public-read ACL does not necessarily expose anonymous reads; test both upload
and download behavior before using a public media endpoint.

For a separate public-object gateway, additionally provide `reader` (local
service-account name) and `reader_credentials_file` (absolute private path).
The role creates a separate key with no bucket-management privilege and grants
that principal READONLY solely on the declared bucket; it refuses unrelated
existing grants. The gateway's key cannot upload or delete. The reader task is
skipped in Ansible check mode because a new bucket may not yet exist.
