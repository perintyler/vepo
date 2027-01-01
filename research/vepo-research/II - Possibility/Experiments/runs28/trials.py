import floors
from rival import *
from pathlib import Path
from menus import count_snapshots,menu
from line_edits import compile_family
import sys,json
from closure import Work
base=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(base/'menus26'))
from measure import frames,certify
from source import fetch,direct

def fresh():
    home=base/'search14'
    pins=(home/'pins.txt').read_text().splitlines()
    index=json.loads((home/'sources.json').read_text())
    for a,b in [(2,0),(4,2),(6,4),(6,0)]:
        old,new=(fetch(index,sys.argv[1],pins[i]) for i in (a,b))
        f=compile_family(old,new)
        print('acquire',a,b,len(set(old)|set(new)),sum(map(len,old.values()))+sum(map(len,new.values())),len(f.gains),len(f.clauses),flush=True)
        yield str(a)+str(b),f.clauses,f.gains,(f,old,new)

def compare(name,r,g,off=0):
    result=None
    logs=[]
    for fn in [_product,allpairs,monotone]:
        floors._product=fn
        w=Budget()
        try: table=floors.frontier(g,r,off=off,budget=w)
        except (ValueError,OverflowError) as ex:
            print('stop',name,fn.__name__,str(ex),w,flush=True)
            continue
        logs.append(w.candidates)
        if result is None: result=table
        else: assert table==result
    if result!=None:
        print('work',name,len(result),w.states,w.labels,w.steps,w.scans,logs,flush=True)
    return result

def main():
    oldrows={(tag,mode):r for tag,mode,r in json.loads((base/'frontier27'/'results.json').read_bytes())}
    for name,r,g in frames():
        for mode in (['global','frozen'] if name=='relative' else ['global']):
            off=16528350247886459560174 if mode=='frozen' else 0
            result=compare(name+'-'+mode,r,g,off=off)
            if result is None: continue
            assert [(m.guaranteed,(m.high<<len(g))|m.low) for m in result]==[(v,w) for v,c,w in oldrows[name,mode]]
    work=Work(max_subproblems=80,max_visits=20000000)
    visits=0
    for name,r,g,(f,old,new) in fresh():
        table=compare(name,r,g)
        if table is None: continue
        n=len(g)
        for c in [0,10,100,1+sum(map(abs,g))]:
            m=menu(g,r,c,work=work)
            q=max(table,key=lambda x:(x.guaranteed+c*x.optional.bit_count(),x.optional.bit_count()))
            assert (m.guaranteed,m.low,m.high)==(q.guaranteed,q.low,q.high)
        for m in table:
            if visits+len(r)>5000000: raise OverflowError
            visits+=len(r)
            certify(m,r,g,0)
        floor=(table[0].guaranteed*9+9)//10
        m=floors.at_least(table,floor)
        adverse=m.select(m.optional&sum(1<<i for i,v in enumerate(g) if v<0))
        check=direct(old,new)
        for mask in [m.low,m.high,adverse]: assert check(f.materialize(mask))
        count=count_snapshots(f,m,limit=50000)
        print('floor',name,floor,m.guaranteed,m.optional.bit_count(),count==1<<m.optional.bit_count(),count.bit_length()-1,flush=True)
        print('witness',name,m.low,m.high)
    print('flow',work.subproblems,work.arc_visits,'clauses',visits)

if __name__=='__main__':
    from floors import _product
    main()
