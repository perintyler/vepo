from hubs import *
import random,itertools
from valid import step
rng=random.Random(8101)
def mask(row,selection):
    return union(row[i] for i in range(len(row)) if selection>>i&1)
def oracle(rows,work):
    h=Counter()
    b=Counter()
    for xs in itertools.product(*rows):
        h[union(xs).bit_count()]+=1
    for ys in itertools.product(*(range(1,1<<len(r)) for r in rows)):
        work['brute']+=1
        assert work['brute']<=3000000
        c=union(mask(t,y) for t,y in zip(rows,ys)).bit_count()
        b[c]=max(b[c],math.prod(x.bit_count() for x in ys))
    for opt,expected in [('single',h),('menus',b)]:
        actual=distribution(rows,work,opt)
        assert {k:v for k,(v,s) in actual.items()}==expected
w=Counter()
for i in range(150):
    oracle([[0]+[rng.randrange(32) for _ in range(rng.randrange(4))] for j in range(rng.randint(1,4))],w)
oracle([[0,1,2]],w)
print('tiny',w)
data=load(Path(sys.argv[1]))
for tag in ['1','10000']:
    names,tables,var,f,c,work=impacts(data,int(tag))
    n=len(names)
    anchor=[0]*len(data[1])
    for trial in range(80):
        xs=[rng.randrange(len(r)) for r in f]
        chosen=anchor[:]
        for p,x in zip(var,xs):chosen[p]=x
        paid=union(r[x] for r,x in zip(f,xs))
        charged=union(r[x] for r,x in zip(c,xs))
        assert paid&~charged==0
        for root in [names.index(b'run_cli'),rng.randrange(n),rng.randrange(n)]:
            q=1<<root
            assert bool(paid&q)==(step(tables,anchor,q)!=step(tables,chosen,q))
    for mode,rows in [('fine',f),('coarse',c)]:
        h,b=json.loads(Path(tag+mode+'.json').read_bytes())
        for k,(v,menu) in b.items():
            assert math.prod(x.bit_count() for i,x in menu)==v
            assert union(mask(rows[i],x) for i,x in menu).bit_count()==int(k)
        keys=sorted(map(int,b))
        print('curve',tag,mode,min(i for i in keys if b[str(i)][0]>=10**12),max((j-i,i,j) for i,j in zip(keys,keys[1:])))
        if mode=='fine':
            mus=sorted(map(int,h))
            print('single gap',max((j-i,i,j) for i,j in zip(mus,mus[1:])))
            largest=[x for r in rows for x in r if x.bit_count()>=n//10]
            common=(1<<n)-1
            for x in largest:common&=x
            rest=union(x for r in rows for x in r if x.bit_count()<n//10)
            small=math.prod(sum(x.bit_count()<n//10 for x in r) for r in rows)
            print('threshold',len(largest),common.bit_count(),rest.bit_count(),small)
