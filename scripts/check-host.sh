#!/bin/bash
# Checks whether this computer is ready to run minicloud servers.

MIN_FREE_GB=20
PROBLEMS=0

ok() {
	echo "OK: $1"
}

problem() {
	echo "PROBLEM: $1"
	PROBLEMS=$((PROBLEMS + 1))
}

echo "Checking this computer..."

if [ -e /dev/kvm ]; then 
	ok "KVM is available"
else 
	problem "KVM is not available, turn on virtualization in the BIOS"
fi 

if command -v virsh > /dev/null; then
	ok "virsh is installed"
else 
	problem "virsh is missing, install libvirt-clients"
fi

FREE_GB=$(df --output=avail -BG / | tail -1 | tr -dc '0-9')
if [ "$FREE_GB" -ge "$MIN_FREE_GB" ]; then
	ok "$FREE_GB GB of disk space is free"
else 
	problem "only $FREE_GB GB is free, at least $MIN_FREE_GB GB is needed"
fi

if [ "$PROBLEMS" -gt 0 ]; then
	echo "Not ready: $PROBLEMS problem(s) found"
	exit 1
fi

echo "Ready to run servers!"
