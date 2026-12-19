def f(x): return x+1
def test_f():
    for i in range(3):
        assert f(i) == i+1
