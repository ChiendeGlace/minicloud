# Day 1: first server

1. Checked my laptop: `scripts/check-host.sh`
2. Downloaded AlmaLinux and made a disk from it: `qemu-img create`
3. Created the server web1: `virt-install`
4. Logged in with SSH and installed nginx
5. Opened the firewall and published my page

Learned: after `mv`, a file keeps its old SELinux label. Fix: `restorecon`.

To fix: the server name was not set automatically.
