def check(v):
    assert isinstance(v,int)
    assert v>0
def test_ok():
    check(5)
