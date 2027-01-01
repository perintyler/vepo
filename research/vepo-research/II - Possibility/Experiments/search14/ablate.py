from compare import *
from circuit import support
from itertools import chain

def kbest(g,f,free,constrained):
    c=Circuit()
    root=c.compile(f)
    if not constrained:
        root=c.product([root]+[c.both(i) for i in free])
    labels={0:[],1:[(0,0)]}
    generated=0
    for k,(op,i,j) in enumerate(c.nodes[2:],2):
        if op=='lit':
            labels[k]=[(g[i-1],-(1<<(i-1)))] if i>0 else [(0,0)]
            continue
        if op=='+': options=labels[i]+labels[j]
        else: options=[(a+b,m+n) for a,m in labels[i] for b,n in labels[j]]
        generated+=len(options)
        labels[k]=sorted(options,reverse=True)[:5]
    chosen=[i for i in free if constrained and g[i-1]>0]
    gain=sum(g[i-1] for i in chosen)
    mask=sum(1<<(i-1) for i in chosen)
    return [(a+gain,mask-b) for a,b in labels[root]],len(c.nodes),generated,c.work['restriction_slots']

if __name__=='__main__':
    idx=json.loads((Path(__file__).parent/'sources.json').read_bytes())
    records=json.loads((Path(__file__).parent/'winners.json').read_bytes())
    for i in range(6):
        old,new=[fetch(idx,sys.argv[1],ref) for ref in (pins[i+1],pins[i])]
        family=compile_family(old,new)
        g,f=family.gains,family.clauses
        free=sorted(set(range(1,len(g)+1))-support(f))
        on=sum(1<<(j-1) for j in free if g[j-1]>0)
        off=sum(1<<(j-1) for j in free if g[j-1]<=0)
        expected=[(s,int(h,16)) for s,h in records[2*i]['winners']]
        varied=0
        for _,m in expected[1:]: varied|=expected[0][1]^m
        print(i,'free / differing free / differing constrained',len(free),((on|off)&varied).bit_count(),(varied&~(on|off)).bit_count())
        for constrained in (False,True):
            independent,*counts=kbest(g,f,free,constrained)
            work=Work()
            got=ranked(g,f,5,on=on if constrained else 0,off=off if constrained else 0,work=work)
            assert independent==got and (constrained or got==expected)
            print('fixed',constrained,'dnnf allocated candidates slots',*counts,'flow ties problems visits',work.tied,work.subproblems,work.arc_visits,'scores',[s for s,_ in got],flush=True)
