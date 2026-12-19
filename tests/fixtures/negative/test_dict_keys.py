def conf(): return {"host":"h","port":1}
def test_conf():
    c=conf()
    assert "host" in c
    assert c["port"] == 1
