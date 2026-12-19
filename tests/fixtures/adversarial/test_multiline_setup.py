def build(x):
    return {"x":x, "y":x+1}
def test_build():
    out = build(
        3
    )
    assert out["y"] == 4
