import argparse
import libvirt 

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

parser = argparse.ArgumentParser(description="A mini EC2 on your own computer")
commands = parser.add_subparsers(dest="command", required=True)
commands.add_parser("list", help="show all servers")
start_parser = commands.add_parser("start", help="start a server")
start_parser.add_argument("name")
stop_parser = commands.add_parser("stop", help="stop a server")
stop_parser.add_argument("name")

args = parser.parse_args()

conn = libvirt.open("qemu:///system")

if args.command == "list":
    list_servers(conn)
elif args.command == "start":
    start_server(conn, args.name)
elif args.command == "stop":
    stop_server(conn, args.name)

conn.close()