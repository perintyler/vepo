from fronts import *
from operator import and_
from functools import reduce
def merged(a,full0,full1,small0,small1,n):
    result=[]
    w=n+1-len(full0)
    for k,(v,c,x) in enumerate(a):
        add=[]
        if k<len(full0):add.append((full0[k],small0[k]))
        if k>=w:add.append((full1[k-w],small1[k-w]))
        for full,small in add:
            assert full[0]>=small[0] and small[0]<=v
            if small[0]==v:c-=small[1]
        assert c>=0
        out=v,c,x
        for full,small in add:out=best(out,full)
        assert out[1]>0
        result.append(out)
    return result
class Core(Solver):
    def run(self,threshold=10):
        wide=[m for m,i,v in self.data if m.bit_count()>=threshold]
        C=reduce(and_,wide,0 if not wide else self.U)
        if not C:return super().run()
        base=tuple(row for row in self.data if row[0].bit_count()<threshold)
        return merged(self.solve(self.U,base),
                      *(self.split(self.U,items,C,x) for items in (self.data,base) for x in (0,C)),
                      self.U.bit_count())
def run(f,tag,folder):
    solver=Core(f,'dynamic')
    try:result=solver.run()
    except OverflowError as e:
        print(tag,'cap',e,solver.w,flush=True)
        return
    for k,(v,c,x) in enumerate(result):
        assert x.bit_count()==k and f.total-f.cost(x)==v
    assert f.concrete(result[f.n//2][2])==f.total-result[f.n//2][0]
    print(tag,'ok',f.total-result[f.n//2][0],result[f.n//2][1],solver.w,f.d.visits,flush=True)
    Path(folder,tag+'core.json').write_text(json.dumps([(f.total-v,c,x) for v,c,x in result]))
if __name__=='__main__':
    for tag in tags:run(Family(tag),tag,sys.argv[1])
