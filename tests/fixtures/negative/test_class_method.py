class Calc:
    def add(self,a,b): return a+b
def test_calc():
    c=Calc()
    assert c.add(1,2)==3
