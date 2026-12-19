def parse_name(s):
    parts = s.split()
    return {"first": parts[0], "last": parts[-1]}

def test_parse_name():
    out = parse_name("Ada Lovelace")
    assert out["first"] == "Ada"
    assert out["last"] == "Lovelace"
