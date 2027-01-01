from records659 import *
from proof636 import model

def instances():
    log=Path(__file__).with_name('record.log').read_text()
    saved={tuple(p):{tuple(r):[(tuple(Q),set(map(tuple,R))) for Q,R in choices] for r,choices in data}
           for p,data in (json.loads(line[7:]) for line in log.splitlines() if line.startswith('proofs '))}
    for p,V,B,T,G,D,K,plan in problems():
        yield p,V,B|set(G)|{(-1,),(-2,)},T,D,saved[p]

def check(p,V,B,T,D,records):
    w=Work()
    h=Work()
    mandatory={}
    for r,choices in records.items():
        rows=sorted(B|T-{r})
        for Q,R in sorted(choices,key=lambda pair:(len(pair[1]),len(pair[0]),pair[0])):
            pins={t for i in Q for t in D[i]}-{TRUE}
            alt=explain(rows,pins,w)
            if alt is not None:
                assert alt&T
                continue
            w.charge("witnesses",1,200)
            x=model(V,rows,tuple(-t for t in pins),[],h)
            if x is None:continue
            assert valid(x,rows) and set(Q)<=labels(x,D) and not valid(x,[r])
            assert refuted(sorted(B|R),[tuple(pins)],w)[0]
            mandatory[r]=(Q,x)
            print('private',json.dumps([p,r,Q,hex(sum(1<<i for i in V if x[i]))]))
            break
    print('bounds',p,len(mandatory),len(records),dict(w),dict(h))
    print('remaining',p,sorted(records.keys()-mandatory.keys()))
    return mandatory
if __name__=='__main__':
    for args in instances():check(*args)
