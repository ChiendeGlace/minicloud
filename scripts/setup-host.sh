#!/bin/bash
# Prepares an Ubuntu computer to run minicloud servers.

set -euo pipefail

SCRIPT_DIR=$(dirname "$0")

echo "Installing packages..."
sudo apt update 
sudo apt install -y qemu-system-x86 qemu-utils libvirt-daemon-system libvirt-clients virtinst git curl

"$SCRIPT_DIR/check-host.sh"

