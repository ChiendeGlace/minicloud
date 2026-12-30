from fastapi import FastAPI 
import libvirt
import minicloud
from fastapi.responses import FileResponse

app = FastAPI()

@app.get("/")
def home():
    return FileResponse("index.html")

@app.get("/servers")
def servers():
    conn = libvirt.open("qemu:///system")
    return minicloud.get_servers(conn)
    conn.close()
    return result 

@app.post("/servers/{name}/start")
def start(name):
    conn = libvirt.open("qemu:///system")
    minicloud.start_server(conn, name)
    conn.close()
    return {"ok": True}

@app.post("/servers/{name}/stop")
def stop(name):
    conn = libvirt.open("qemu:///system")
    minicloud.stop_server(conn, name)
    conn.close()
    return {"ok": True}

@app.post("/servers/{name}/launch")
def launch(name):
    conn = libvirt.open("qemu:///system")
    minicloud.launch_server(conn, name)
    conn.close()
    return {"ok": True}

@app.post("/servers/{name}/delete")
def delete(name):
    conn = libvirt.open("qemu:///system")
    minicloud.delete_server(conn, name)
    conn.close()
    return {"ok": True}