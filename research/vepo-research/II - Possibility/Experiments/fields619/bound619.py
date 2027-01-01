from opt619 import *
def run():
    ub=Fraction(next(row.split()[4] for row in (local/'split.log').read_text().splitlines() if row.startswith('model 1135 False ')))
    for mode,on,off in [('direct',[1135],[]),('union',[1135],[]),('wide',[1135],[924]),('wide',[1135,924],[])]:
        inv,K,active,rules=problem(mode=='wide')
        if mode=='union':inv=load_fields()[0]
        rng=Random(614)
        signed={j:10000*rng.randint(-10,10) for j in sorted(inv.older|inv.newer)}
        w=Work()
        try:
            obj,raw,x,actual=choose(inv,signed,on,off,work=w)
        except (OverflowError,Infeasible) as e:
            print('stop',mode,on,off,type(e).__name__,str(e),dict(w))
            continue
        assert all(satisfies(c,x) for c in inv.clauses)
        print('bound',mode,on,off,float(obj),float(obj-ub),len(actual),dict(w))
        print('model',mode,len(on),raw,str(obj),hex(sum(1<<i for i in x if x[i])))
        if mode!='wide' and obj>=ub:break
if __name__=='__main__':run()
