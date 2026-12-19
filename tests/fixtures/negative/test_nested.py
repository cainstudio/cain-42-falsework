def f(): return {"a":{"b":2}}
def test_f():
    assert f()["a"]["b"] == 2
