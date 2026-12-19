class C:
    def __enter__(self): return self
    def __exit__(self,*a): return False
def test_c():
    with C() as c:
        assert c is not None
