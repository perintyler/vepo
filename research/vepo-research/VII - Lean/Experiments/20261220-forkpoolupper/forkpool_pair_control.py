"""Score both actual packets and compare the class predicate."""
from forkpool_controls import execute
from forkpool_fan_control import parse,score
from range_sheet_control import distances

pre="""def tryBoth (ids : Word) (es : Edges) (T i k : Nat) : IO Unit := do
  IO.println (pairBits ids es T i k)
  IO.println (ForkPool.classify ids es T i k)
  for p in [ForkPool.first ids T i,second ids T i k] do
    IO.println p.rows
    IO.println p.inputs
"""


def call(ids,g,t,i,k):
    return f"  tryBoth {ids} {g} {t} {i} {k}\n"


def member(ids,g,i):
    ds=[distances(g,x) for x in ids]
    return (all(d.get(i)==1 for d in ds) and
            all(y==x or y not in d for x,d in zip(ids,ds) for y in ids) and
            all(sum(d.get(y)==1 for d in ds)<=1 for y in range(i) if y not in ids))


def check(lines,ids,g,t,i,k):
    bits=parse(next(lines))
    answer=parse(next(lines))
    assert answer==all(bits)
    es=g[:]
    n=len(ids)
    for j,bit in enumerate(bits):
        rows,tips=parse(next(lines)),parse(next(lines))
        assert len(rows)==[n+3,max(n,k)][j]
        assert sum(len(ps) for _,ps in rows)==[2*n+2,n*(max(n,k)-1)][j]
        assert len(tips)==len(set(tips)) and set(tips)<=set(x for x,_ in rows)
        assert min(x for x,_ in rows)>=t and not set(x for x,_ in rows)&set(x for x,_ in es)
        values=score(es,rows,tips)
        assert bit==(min(values,key=lambda x:(values[x],x),default=None)==i)
        es.extend((x,y) for x,ps in rows for y in ps)
    print(ids,g,i,k,bits,member(ids,g,i))
    return answer


def run(where,build=False):
    ids=[2,3]
    g=[(2,0),(3,0)]
    loop=g+[(0,1),(1,3)]
    dag=g+[(2,1),(1,3)]
    cases=[(ids,a,5,0,k) for a,k in [(g,3),(g[:1],3),(dag,2),(dag,3),(loop,3),(loop,4)]]
    src=pre+"#eval do\n"+"".join(call(*p) for p in cases)
    lines=iter(execute(where,src))
    assert [check(lines,*p) for p in cases]==[True,False,True,False,True,False]
    assert not list(lines)
    print("Both short horizons admit false positives")
