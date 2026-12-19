def f(): return "banana"
def test_f():
    assert f().count("a") == 3
