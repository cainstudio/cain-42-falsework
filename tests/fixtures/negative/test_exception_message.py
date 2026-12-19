import pytest
def f():
    raise ValueError("bad")
def test_msg():
    with pytest.raises(ValueError, match="bad"):
        f()
