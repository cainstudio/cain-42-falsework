def is_ok(x):
    return x > 0
def test_is_ok():
    assert is_ok(1) is True
    assert is_ok(-1) is False
