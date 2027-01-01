"""Independent packetization by replaying saved chronological bodies."""
from collections import Counter
from pathlib import Path
from itertools import pairwise
import sys
from trace import load, serial, lines, matches, metrics, prepare, reach
if '--slot' in sys.argv:
    # trace.py already added the saved module directory
    assert Path(sys.path[0]).name=='delta-algebra'
from line_order import File, Hunk, START, END
import line_order
if '--slot' in sys.argv:
    assert Path(line_order.__file__).resolve().parent==Path(sys.path[0])
print('module',Path(line_order.__file__).parent.name,flush=True)


def packets(versions,r,edges,amount):
    first,raw=versions[0]
    state=File(first,lines(raw))
    assert state.read()==raw
    result={}
    amount['fresh']+=len(lines(raw))+1
    for job,raw in versions[1:]:
        view=list(state.items())
        names=[START]+[t for t,_ in view]+[END]
        old=[v for _,v in view]
        new=lines(raw)
        hunks=[]
        a=b=0
        for i,j in list(matches(old,new))+[(len(old),len(new))]:
            if a!=i or b!=j:
                low=max(0,1+a-r)
                high=min(len(names),1+i+r)
                hunks.append(Hunk(tuple(names[low:high]),1+a-low,1+i-low,tuple(new[b:j])))
                amount['killed']+=i-a+1
                amount['fresh']+=j-b+1
            a,b=i+1,j+1
        amount['read']+=len({pair for h in hunks for pair in pairwise(h.span)})
        result[job]=hunks
        deps=state.apply(job,hunks)
        edges.update((u,job) for u in deps)
        assert state.read()==raw
    return result


def replay(versions,ops,rank):
    first,raw=versions[0]
    state=File(first,lines(raw))
    for job in sorted(ops,key=lambda j:rank[j]):
        state.apply(job,ops[job])
    assert state.read()==versions[-1][1]


def main():
    n,paths,regular,opaque=load()
    for r in (1,3):
        totals=Counter()
        edges=serial(opaque)
        calls={p:packets(v,r,edges,totals) for p,v in regular.items()}
        closure,rank=metrics(n,edges)
        compare=serial(opaque)
        for p,versions in regular.items():
            prepare(versions,'right',r,compare,Counter())
            replay(versions,calls[p],rank)
        assert closure==reach(n,compare)
        print(r,dict(totals),'exact closure and successful reordered replay',flush=True)

if __name__=='__main__':
    main()
