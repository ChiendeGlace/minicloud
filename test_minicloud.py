from pathlib import Path
import minicloud
import pytest

class FakeServer:
    def __init__(self, active, cards):
        self.active = active
        self.cards = cards

    def isActive(self):
        return self.active

    def interfaceAddresses(self, source):
        return self.cards

class FakeConn:
    def __init__(self, server):
        self.server = server 
    
    def lookupByName(self, name):
        return self.server

# Testing user data
def test_user_data_has_hostname():
    path = minicloud.write_user_data("web9")
    text = Path(path).read_text()
    assert "hostname: web9" in text

def test_user_data_installs_nginx():
    path = minicloud.write_user_data("web9")
    text = Path(path).read_text()
    assert "packages:" in text
    assert "- nginx" in text

# Finding the address 

def test_find_ip_returns_address():
    server = FakeServer(True, {"vnet0": {"addrs": [{"addr": "192.168.122.50"}]}})
    assert minicloud.find_ip(server) == "192.168.122.50"

def test_find_ip_without_address():
    server = FakeServer(True, {})
    assert minicloud.find_ip(server) is None


# Does it refuse when it should?
def test_get_ip_stops_when_server_is_off():
    conn = FakeConn(FakeServer(False, {}))
    with pytest.raises(SystemExit, match="is not running"):
        minicloud.get_ip(conn, "web9")

def test_create_disk_refuses_existing_disk(tmp_path, monkeypatch):
    monkeypatch.setattr(minicloud, "IMAGES", str(tmp_path))
    monkeypatch.setattr(minicloud.subprocess, "run", lambda *args, **kwargs: None)
    disk = tmp_path / "web9.qcow2"
    disk.write_text("important data")
    with pytest.raises(SystemExit, match="already has a disk"):
        minicloud.create_disk("web9")

def test_check_port_stops_when_nobody_answers():
    with pytest.raises(SystemExit, match="still starting"):
        minicloud.check_port("web9", "127.0.0.1", 1)