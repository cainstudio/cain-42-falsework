def f(): return 0.1+0.2
def test_f():
    assert abs(f()-0.3) < 1e-9
