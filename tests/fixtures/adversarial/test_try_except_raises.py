def f():
    raise RuntimeError("x")
def test_f():
    try:
        f()
    except RuntimeError as e:
        assert str(e) == "x"
