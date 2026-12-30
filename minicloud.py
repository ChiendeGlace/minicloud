import argparse
import libvirt 
import subprocess
from pathlib import Path
import sys
import webbrowser

def list_servers(conn):
    for server in conn.listAllDomains():
        if server.isActive():
            state = "running"
        else:
            state = "stopped"
        print(server.name(), state)


def start_server(conn, name):
    server = conn.lookupByName(name)
    if server.isActive():
        print(name, "is already running")
    else:
        server.create()
        print(name, "started")

def stop_server(conn, name):
    server = conn.lookupByName(name)
    if server.isActive():
        server.shutdown()
        print(name, "stopped")
    else:
        print(name, "server not running")

### Server creation
IMAGES = "/var/lib/libvirt/images"

def create_disk(name):
    base = f"{IMAGES}/alma10-base.qcow2"
    disk = f"{IMAGES}/{name}.qcow2"
    if Path(disk).exists():
        sys.exit(f"{name} already has a disk, so I stopped")
    subprocess.run(
        ["sudo", "qemu-img", "create", "-f", "qcow2", "-F", "qcow2", "-b", base, disk, "20G"],
        check=True,
    )
    print("Creating", disk)
    return disk

def write_user_data(name):
    key = (Path.home() / ".ssh/id_ed25519.pub").read_text().strip()
    text = f"""#cloud-config
hostname: {name}
ssh_authorized_keys:
  -  {key}
packages:
  - nginx
  - firewalld
runcmd:
  - systemctl enable --now nginx firewalld
  - firewall-cmd --permanent --add-service=http
  - firewall-cmd --reload
  - rm -f /usr/share/nginx/html/index.html
  - echo "<h1>Hello from {name}</h1>" > /usr/share/nginx/html/index.html
"""
    path = f"/tmp/{name}-user-data"
    Path(path).write_text(text)
    return path

def create_server(name, disk, user_data):
    subprocess.run(
        ["sudo", "virt-install", 
         "--name", name, 
         "--memory", "2048",
         "--vcpus", "2",
         "--cpu", "host-passthrough",
         "--import",
         "--disk", f"path={disk},bus=virtio",
         "--network", "network=default,model=virtio",
         "--cloud-init", f"user-data={user_data}",
         "--osinfo", "almalinux9",
         "--graphics", "none",
         "--noautoconsole"],
        check=True,
    )

def launch_server(conn, name):
    disk = create_disk(name)
    user_data = write_user_data(name)
    print("Wrote", user_data)
    create_server(name, disk, user_data)
    print("Launching", name)


### Server deletion
def  delete_server(conn, name):
    server = conn.lookupByName(name)
    if server.isActive():
        server.destroy()
    server.undefine()
    subprocess.run(["sudo", "rm", f"{IMAGES}/{name}.qcow2"], check=True)
    print(name, "deleted")

### Connecting to the server
def get_ip(conn, name):
    server = conn.lookupByName(name)
    if not server.isActive():
        sys.exit(f"{name} is not running")
    source = libvirt.VIR_DOMAIN_INTERFACE_ADDRESSES_SRC_LEASE
    for card in server.interfaceAddresses(source).values():
        for address in card["addrs"]:
            return address["addr"]
    sys.exit(f"{name} has no address yet, try again in a minute")

def connect_server(conn, name):
    ip = get_ip(conn, name)
    subprocess.run(["ssh", f"almalinux@{ip}"])

def open_server(conn, name):
    ip = get_ip(conn, name)
    webbrowser.open(f"http://{ip}")

parser = argparse.ArgumentParser(description="A mini EC2 on your own computer")
commands = parser.add_subparsers(dest="command", required=True)
commands.add_parser("list", help="show all servers")
start_parser = commands.add_parser("start", help="start a server")
start_parser.add_argument("name")
stop_parser = commands.add_parser("stop", help="stop a server")
stop_parser.add_argument("name")
launch_parser = commands.add_parser("launch", help="launch a server")
launch_parser.add_argument("name")
delete_parser = commands.add_parser("delete", help="delete a server")
delete_parser.add_argument("name")
connect_parser = commands.add_parser("connect", help="connect to a server")
connect_parser.add_argument("name")
open_parser = commands.add_parser("open", help="open the web server in the browser")
open_parser.add_argument("name")


args = parser.parse_args()

conn = libvirt.open("qemu:///system")

if args.command == "list":
    list_servers(conn)
elif args.command == "start":
    start_server(conn, args.name)
elif args.command == "stop":
    stop_server(conn, args.name)
elif args.command == "launch":
    launch_server(conn, args.name)
elif args.command == "delete":
    delete_server(conn, args.name)
elif args.command == "connect":
    connect_server(conn, args.name)
elif args.command == "open":
    open_server(conn, args.name)

conn.close()