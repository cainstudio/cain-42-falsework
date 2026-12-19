from unittest.mock import Mock

def test_called():
    m = Mock()
    m.do()
    assert m.do.called
