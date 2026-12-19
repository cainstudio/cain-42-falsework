def write(p,txt):
    p.write_text(txt)
def test_write(tmp_path):
    f=tmp_path/"x.txt"
    write(f,"hi")
    assert f.read_text()=="hi"
