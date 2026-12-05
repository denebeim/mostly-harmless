# Magrathea IPA server

Tracks [#73](https://github.com/denebeim/mostly-harmless/issues/73) under the
[foundation](foundation.md). This is the first server in the isolated lab.
The entrypoint does not create a VM or change any production host.

## Controller-only plan

From the checkout, with the repository's controller dependencies:

```sh
ansible-playbook -i docs/bootstrap-lab/ipa-inventory-example.ini \
  magrathea_ipa.yaml -e @docs/bootstrap-lab/ipa-example.yaml --check
```

The example is synthetic. The plan does not contact the guest. It requires
one explicit lab target and validates the domain, realm, static address format,
and inventory endpoint. It does not prove isolation or inspect a NAS.

## Before any authorized apply

Confirm the isolated Proxmox bridge, known guest SSH host key, private target
inventory, expected machine ID captured independently, healthy time sync,
and a supported Rocky 9 build. The guest must have one interface and no
gateway route; arrange package access within the lab (or stage signed
packages), and verify host DNS/addressing requirements before bootstrap.
Prepare a suitable firewall policy independently. Do not give the guest
access to production shares, DNS or the private controller inventory.
DNS recursion or IPv6 is not a substitute for enforcing isolation at the
virtual network boundary. Verify that boundary independently.

The apply gate is false unless explicitly enabled in the private profile.
The play refuses a wrong guest, platform, network, or partial install
marker. It calls the pinned FreeIPA server role only if the disposable lab
guest is not configured. An already configured server is checked, not
reinstalled. Production / existing-machine mode is not enabled. Store
Directory Manager and IPA admin passwords in Vault, not inventory or logs.

## Still required

- Prove bootstrap and a repeat run on an authorized disposable lab guest.
- Verify forward/reverse DNS, authentication, private test users and numeric
  identity. Add scoped synthetic identities, automount and recovery after
  coordination with TrueNAS and the regression PR.
- Complete read-only existing-server discovery and prove recovery before
  adding any existing-machine mode. No IPA version upgrade is in scope.
