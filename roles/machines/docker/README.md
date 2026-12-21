# Docker access and IPA

The local docker group remains for declared service accounts. On hosts tagged
both docker and ipa, docker-admins in IPA is the administrator membership source.
The existing IPA sudo rule permits sudo docker. Direct CLI access is additionally
granted to that same group through a POSIX ACL on /run/docker.sock.

There is no per-user docker_uids variable, environment list or membership copy.
A changed IPA membership applies through normal NSS/SSSD login and caching.
Existing processes retain their supplementary groups until a fresh login.

The existing central IPA host-authorization step must succeed first.
The role then resolves the group's numeric GID through NSS during reconciliation,
then renders docker.socket.d/ipa-access.conf. Its ExecStartPost applies the ACL
when systemd creates the socket. The startup command uses the numeric GID so
it does not need to discover a group name during socket startup.

The existing socket gets the same ACL without a Docker/socket restart. The
local owning-group grant and unrelated named ACL entries are preserved.
A changed directory GID removes only the previous grant recorded in this role's
override. Missing/unresolvable groups fail before creating an override.

Set docker_ipa_socket_access: false to remove this role's override and prior
grant. Removing the ipa tag and reconciling the Docker role does the same.
The separate IPA sudo policy is unaffected by this flag. Disabling the direct
grant is not a complete administrator revocation: manage membership and the
central sudo rule in IPA.

## Validation and acceptance

Offline tests exercise the rendered startup command on real disposable Unix
sockets: initial grant, socket recreation, restrictive ACL mask, preserving
local/unrelated grants on removal, and enrolled-host gating. No production
Docker socket is touched by those tests.

Before accepting deployment, verify a fresh IPA administrator session can run
docker ps without sudo; an ordinary nonmember cannot; the local Hermes service
account still has access; repeat convergence makes no changes; a separately
approved socket recreation retains the grant; disable/re-enable behaves as
documented. Do not restart Eddie's Docker daemon just to run this acceptance
while research sessions are active.

Scope: the packaged systemd docker.socket/dockerd -H fd:// layout. Custom or
rootless daemons need their own explicit policy and are refused by this path.
Socket ACL access is root-equivalent, just as the existing sudo Docker rule is.

Ansible check mode previews managed configuration but does not apply or predict
the live ACL command changes. Verify ACL convergence in an approved real run.

No live deployment or service restart was performed while preparing this change.

References:
https://www.freedesktop.org/software/systemd/man/latest/systemd.socket.html
https://man7.org/linux/man-pages/man1/setfacl.1.html
