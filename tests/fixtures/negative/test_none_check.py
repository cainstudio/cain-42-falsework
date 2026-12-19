def maybe(x):
    return None if x<0 else x
def test_maybe():
    assert maybe(-1) is None
    assert maybe(2) == 2
