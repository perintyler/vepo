from coordinated import optimize,graph,_bits
from topology import instances
from select_boxes import value,mean
import json,sys
from pathlib import Path

def components(f,v):
    adj=[0]*v.bit_length()
    for c in f:
        if len(c)!=2: continue
        i,j=[abs(z)-1 for z in c]
        if v>>i&1 and v>>j&1:
            adj[i]|=1<<j
            adj[j]|=1<<i
    while v:
        group=0
        stack=v&-v
        while stack:
            bit=stack&-stack
            group|=bit
            stack=(stack|adj[bit.bit_length()-1])&~group
        yield group
        v^=group

def main():
    rows=[]
    for tag,f,g,off in instances():
        part,arcs,b=graph(g,f,off)
        raw=[m.guaranteed for m in mean.frontier(g,f,off=off)]
        scc=[m.guaranteed for m in mean.frontier([value(x,g) for x in part],[(-i-1,j+1) for i,j in arcs])]
        p,stats=optimize(g,f,off)
        full=[x for x,h,l in p]
        print(tag,'stats',stats)
        assert raw[0]==scc[0]==full[0] and len(scc)==len(full)>=len(raw)
        assert all(x>=y for x,y in zip(full,full[1:]))
        assert all(x>=y for z,w in [(full,scc),(scc,raw)] for x,y in zip(z,w))
        print('width',len(raw)-1,len(scc)-1,len(full)-1,'strict',sum(x>y for x,y in zip(full,scc)))
        for k,(s,h,l) in enumerate(p):
            hi,lo=-h,-l
            assert not lo&~hi and not hi&off and value(hi,g)+value(lo,g)==s
            assert len(list(components(f,hi^lo)))==k
            assert all(any((x>>(a-1)&1) if a>0 else not (x>>(-a-1)&1) for a in c) for c in f for x in (lo,hi))
        for pct in [90,75,99]:
            t=(full[0]*pct+199)//200
            r,c,k=[max(i for i,v in enumerate(z) if v>=2*t) for z in (raw,scc,full)]
            s,h,l=p[k]
            blocks=list(components(f,(-h)^(-l)))
            print(pct,t,r,c,k,'varying',((-h)^(-l)).bit_count(),'ties',sum(x.bit_count()>1 for x in blocks),'slack',s-2*t)
            if pct==90: rows.append((tag,g,t,-l,-h,blocks))
    Path(sys.argv[2]).write_text(json.dumps(rows)+'\n')
if __name__=='__main__': main()
