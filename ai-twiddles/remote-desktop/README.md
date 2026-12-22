# Disposable remote desktop experiment

This creates one new Ubuntu guest using the existing VM lifecycle role, with a QXL/SPICE graphical console instead of the usual serial console. It installs XFCE/X11 and basic local GUI test tools. It does **not** install Opensky, touch a model provider, join identity services, add Docker, modify DNS, or change other VMs. No GPU passthrough. No live deployment has been verified by the author.

## Before running

Use an authorized controller and read the root CONTROLLER.md. Verify an unused VM ID, name, reserved non-conflicting IP, approved template, storage capacity, and network placement. Confirm the selected template has no host shares, passthrough, existing real user files or private app credentials. Use only synthetic desktop data. For containment, ensure the approved network/guest policy restricts access to necessary services and the approved inference endpoint before installing an agent; this playbook does not create or change host network or firewall rules. The guest uses the template's NIC. Do not use a production desktop or general-purpose existing guest.

Create a private input file **outside the public repository**. These values are documentation-only placeholders, NOT usable site settings:

```yaml
desktop_experiment_approved: true
vm:
  name: desktop-test
  id: 9001
  node: example-node
  ip: 192.0.2.20/24
  gateway: 192.0.2.1
  dns: 192.0.2.53
  domain: example.invalid
  storage: example-storage
  template: example-ubuntu-template
  cores: 2
  memory: 4096
  disk: 20G
  tags: []
  local_users: [desktop-test]
  grow_root_filesystem: true
  first_boot_updates: false
  update_packages: false
  create_only: true
  display: qxl
```

Run from the parent repository root after the usual private submodule and controller setup:

```sh
ansible-playbook ai-twiddles/remote-desktop/playbook.yaml -e @/path/to/private-spec.yml --syntax-check
python3 scripts/log-session.py ansible-playbook ai-twiddles/remote-desktop/playbook.yaml -e @/path/to/private-spec.yml
```

Run in full, not with --limit, --tags, --start-at-task or check mode. The create-only flag fails safely on an occupied VM ID, including the same name. This intentionally does not support a second provisioning run. If the first run fails, inspect the guest and logs; do not simply disable create-only. A partial clone may require explicitly approved cleanup or a separately reviewed completion path.

## Console and acceptance

Set a throwaway password for the newly created non-admin desktop-test account using the controller's ordinary SSH path and `sudo passwd desktop-test` on the guest. Do not record that password. In Proxmox VM console select SPICE and open the downloaded .vv file in virt-viewer / remote-viewer on the physical workstation (install client package locally if needed). Do not share clipboard, local files or USB devices. Verify XFCE reports X11, that the account cannot sudo, and that the desktop is synthetic only. No audio device is configured in this first stage.

The next phase is local-agent setup in the disposable desktop after verifying the isolation boundary, model availability, approval/deny UI and explicit stop behavior. Test pointing first. No production service, model replacement, or new public ports.

Rollback: owner reviews exact newly created VM ID/name and removes only that disposable guest via the normal Proxmox controls. Do not remove other machines, templates, disks or SSH trust pins. Clean up the private spec and scoped trust file if appropriate after confirming the guest is gone. No automated destructive cleanup is provided.
