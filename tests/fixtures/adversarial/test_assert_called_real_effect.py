from unittest.mock import Mock
def process(m):
    m.log("x")
    return True
def test_process():
    m=Mock()
    r=process(m)
    assert r is True
    m.log.assert_called_with("x")
