#!/bin/bash
# Prepares an Ubuntu computer to run minicloud servers.

set -euo pipefail

SCRIPT_DIR=$(dirname "$0")

echo "Installing packages..."
sudo apt update 
sudo apt install -y qemu-system-x86 qemu-utils libvirt-daemon-system libvirt-clients virtinst git curl

"$SCRIPT_DIR/check-host.sh"

echo "Setting up the network..."
if sudo virsh net-list --name | grep -qx default; then
    echo "OK: the default network is already on"
else 
    sudo virsh net-start default 
fi 
sudo virsh net-autostart default

IMG=AlmaLinux-10-GenericCloud-latest.x86_64.qcow2
URL=https://repo.almalinux.org/almalinux/10/cloud/x86_64/images
BASE=/var/lib/libvirt/images/alma10-base.qcow2

echo "Setting up the AlmaLinux image..."
if sudo test -e "$BASE"; then
    echo "OK: the base image is already there"
else 
    mkdir -p ~/images
    cd ~/images
    if [ ! -e "$IMG" ]; then
        curl -fLO "$URL/$IMG"
    fi
    curl -fLO "$URL/CHECKSUM"
    sha256sum --ignore-missing -c CHECKSUM
    sudo cp "$IMG" "$BASE"
fi

echo "This computer is ready for minicloud!"