class U:
    def __init__(self,n): self.n=n
def test_u():
    u=U("a")
    assert u.n == "a"
