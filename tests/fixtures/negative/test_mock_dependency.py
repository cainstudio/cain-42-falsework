from unittest.mock import Mock

def greet(mailer, name):
    msg = f"hi {name}"
    mailer.send(msg)
    return msg

def test_greet_returns_message():
    mailer = Mock()
    result = greet(mailer, "alice")
    assert result == "hi alice"
