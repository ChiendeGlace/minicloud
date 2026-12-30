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
