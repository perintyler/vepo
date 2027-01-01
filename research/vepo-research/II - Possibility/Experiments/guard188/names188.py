from guard188 import *
from query_packets import parse,rows,trace
def run(args):
    for (t,f),(z,rootids,A) in zip(cases(args),kernels(),strict=True):
        assert t==z
        conditional=[r for r in A if r[0]!=r[1]]
        w=Work()
        upper=[r[1] for r in conditional]
        v,c,m=hit(upper,w)
        assert v<=2 and c<=500
        active=union(upper)
        selections=[sum(q) for q in combinations(bits(active),v) if all(sum(q)&a for a in upper)]
        assert len(selections)==c
        tables,names=parse(f,Counter())
        table=rows(tables[1])
        assert len(names)==len(rootids)
        def quality(mask):
            batch=[name for r,name in zip(rootids,names) if mask&r]
            num=sum(bool(mask&a) for a,b,*_ in A)-len(conditional)
            assert num>=0 and all(bool(a&mask)==bool(b&mask) for a,b,*_ in A)
            return num,len(trace(table,batch,w)),[s.decode() for s in batch]
        scores=list(map(quality,selections))
        print(t,v,len(conditional),quality(m),min(scores),max(scores),len(trace(table,names,w)),flush=True)
run(sys.argv[1:])
