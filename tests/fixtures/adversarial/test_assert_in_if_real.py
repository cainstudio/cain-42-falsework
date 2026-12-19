def f(x): return x
def test_f():
    v=f(1)
    if v:
        assert v == 1
