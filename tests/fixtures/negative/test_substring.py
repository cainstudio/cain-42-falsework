def msg(): return "error: bad input"
def test_msg():
    m=msg()
    assert m.startswith("error:")
