import pytest
def parse(s):
    return int(s)
def test_parse_bad():
    with pytest.raises(ValueError):
        parse("x")
