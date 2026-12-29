import libvirt 

conn = libvirt.open("qemu:///system")

for server in conn.listAllDomains():
    if server.isActive():
        state = "running"
    else:
        state = "stopped"
    print(server.name(), state)

conn.close()