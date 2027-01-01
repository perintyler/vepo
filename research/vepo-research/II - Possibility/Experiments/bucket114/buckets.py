from orders import *

def subsets(m):
    s=m
    while True:
        yield s
        if not s:break
        s=(s-1)&m

def contract(solver,children,terms,b,m,size):
    table={}
    for y in subsets(m):
        out=[None]*(size+1)
        for i in (0,1):
            x=y|b*i
            gain=sum(v for a,side,v in terms if not a&(~x if side else x))
            frontier=[(gain,1,b*i)]
            for k,h,rows in children:
                frontier=solver.convolve(frontier,rows[k&x])
            assert len(frontier)==size
            solver.charge('merges',size,10000000)
            for j,entry in enumerate(frontier,i):out[j]=best(out[j],entry)
        table[y]=out
    return table

class Buckets(Solver):
    def charge(self,k,num,limit):
        super().charge(k,num,10000000 if k=='merges' else limit)
    def narrow(self,base):
        (cells,ops,peak,rows,width,j),seq,touches=choose(self.U,base)
        print('plan',cells,ops,peak,rows,width,j,touches,flush=True)
        if peak>400000 or ops>10000000 or rows>2000000:raise OverflowError
        tables=[]
        for b,m,size in seq:
            children=sorted((t for t in tables if t[0]&b),key=lambda a:a[1])
            tables=[t for t in tables if not t[0]&b]
            active=[q for q in base if q[0]&b]
            base=[q for q in base if not q[0]&b]
            assert all(not v&~(b|m) for v in [k for k,h,_ in children]+[q[0] for q in active])
            tables.append((m,size,contract(self,children,active,b,m,size)))
            del children
        assert not base
        out=[(0,1,0)]
        for m,size,t in sorted(tables,key=lambda row:row[1]):
            assert not m
            out=self.convolve(out,t[0])
        assert self.w['merges']==ops
        return out
    def run(self):
        base=tuple(r for r in self.data if r[0].bit_count()<10)
        C=reduce(and_,(m for m,i,v in self.data if m.bit_count()>=10),self.U)
        assert C
        return merged(self.narrow(base),
                      *(self.split(self.U,items,C,x) for items in (self.data,base) for x in (0,C)),
                      self.U.bit_count())
def check(f):
    s=Buckets(f,'dynamic')
    result=s.narrow(s.data)
    expected=[None]*(f.n+1)
    for x in range(1<<f.n):
        j=x.bit_count()
        expected[j]=best(expected[j],(f.total-f.concrete(x),1,x))
    assert expected==result
if __name__=='__main__':
    rng=Random(11402)
    for n in range(2,9):
        m=[rng.randrange(1<<n) for _ in range(6)]
        check(Family(fixture=([[] for _ in m],m,n)))
    for tag in tags:
        f=Family(tag)
        s=Buckets(f,'dynamic')
        try:result=s.run()
        except OverflowError as e:
            print(tag,'cap',e,s.w,flush=True)
            continue
        for i,(v,c,x) in enumerate(result):
            assert x.bit_count()==i and f.total-v==f.cost(x)
        assert f.concrete(result[f.n//2][2])==f.total-result[f.n//2][0]
        print(tag,'ok',f.total-result[f.n//2][0],result[f.n//2][1],s.w,f.d.visits,flush=True)
        out=Path(sys.argv[1],tag+'.json')
        out.write_text(json.dumps([(f.total-v,c,x) for v,c,x in result]))
        if tag!='021':assert out.read_bytes()==(Path(__file__).resolve().parent.parent/'frontier113'/(tag+'core.json')).read_bytes()
