def f(): return "hi"
def test_f():
    assert isinstance(f(), str)
