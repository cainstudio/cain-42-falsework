from unittest.mock import MagicMock

def test_m():
    svc = MagicMock()
    svc.run.return_value = 42
    assert svc.run.return_value == 42
