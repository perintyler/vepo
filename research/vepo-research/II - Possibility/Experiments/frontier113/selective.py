from overlap import *
class Selective(Core):
    def solve(self,U,items):
        if U.bit_count()<=18:return super().solve(U,items)
        self.charge('states',1,40000)
        self.w['skips']+=1
        return self.visit(U,items)
if __name__=='__main__':
    f=Family('021')
    s=Selective(f,'dynamic')
    try:result=s.run()
    except OverflowError as e:print('cap',e,s.w)
    else:
        for k,(v,c,x) in enumerate(result):
            assert x.bit_count()==k and f.total-f.cost(x)==v
        assert f.concrete(result[f.n//2][2])==f.total-result[f.n//2][0]
        print('ok',f.total-result[f.n//2][0],result[f.n//2][1],s.w,f.d.visits)
        Path(sys.argv[1],'021sel.json').write_text(json.dumps([(f.total-v,c,x) for v,c,x in result]))
