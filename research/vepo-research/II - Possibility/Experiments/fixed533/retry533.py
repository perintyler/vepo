from total533 import *
from ast import literal_eval
def main():
    O,F=setup()
    old=Path(__file__).with_name('total.log').read_text().splitlines()
    found={literal_eval(s[7:].rsplit(' ',1)[0]):int(s.rsplit(' ',1)[1]) for s in old if s.startswith('answer ')}
    bad=[p for p in leaves() if p not in found]
    assert len(found)==12 and len(bad)==2
    used=0
    def visit(p):
        nonlocal used
        used+=1
        assert used<=8
        w=Work()
        try:
            z=attempt(O,F,p,w)
            print('answer',p,z)
            return z
        except OverflowError as e:
            print('abort',p,e)
            assert str(e)=='live'
        finally:print('work',p,dict(w))
        return visit(p+(1652,))+visit(p+(-1652,))
    total=sum(found.values())+sum(visit(p+(i,)) for p in bad for i in [1654,-1654])
    print('total',log2(total),total)
if __name__=='__main__':main()
