def build():
    return {"a":1}
def test_build():
    assert build()["a"] == 1
