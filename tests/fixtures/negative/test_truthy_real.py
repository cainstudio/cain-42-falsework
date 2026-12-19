def get(): return [1]
def test_get():
    v=get()
    assert len(v) == 1
