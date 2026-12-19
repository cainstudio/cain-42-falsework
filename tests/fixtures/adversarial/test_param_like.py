def add(a,b): return a+b
def test_add_cases():
    cases=[(1,2,3),(0,0,0)]
    for a,b,expect in cases:
        assert add(a,b)==expect
