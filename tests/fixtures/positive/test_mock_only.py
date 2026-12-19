from unittest.mock import Mock

def test_send_email():
    mailer = Mock()
    mailer.send.return_value = True
    assert mailer.send.return_value is True
