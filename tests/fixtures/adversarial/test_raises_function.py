import pytest

def boom():
    raise ValueError("no")

def test_boom():
    pytest.raises(ValueError, boom)
