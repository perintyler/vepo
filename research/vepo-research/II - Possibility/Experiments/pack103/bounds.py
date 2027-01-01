import sys
from router import *
def stage(t):
    cells=256 if t.cells else 1
    plans=[set() for k in range(cells)]
    special=Counter()
    for (i,k),plan in t.plans.items():
        if plan is None:special[k]+=1
        else:plans[k].add(plan)
    return plans,special
def matching(table,w):
    taken={}
    def augment(i,visited):
        for v in table[i]:
            w['augment']+=1
            assert w['augment']<20000000
            if v in visited:continue
            visited.add(v)
            if v not in taken or augment(taken[v],visited):
                taken[v]=i
                return True
        return False
    size=sum(augment(i,set()) for i in range(len(table)))
    assert size==len(taken)
    return size
def analyze(t):
    plans,special=stage(t)
    w=Counter()
    rows=[]
    for k,items in enumerate(plans):
        for value in range(2 if t.cells else 1):
            table=[(0,)]
            for norm,steps in sorted(items):
                m=sum(b for b,x,y in steps)
                assert m.bit_count()==len(steps)
                z=digit(79) if norm and not value else 0
                assert not m&z
                s=m
                raw=[]
                while True:
                    raw.append(z|s)
                    if not s:break
                    s=(s-1)&m
                table.append(tuple(sorted(raw)))
                w['entries']+=len(raw)
                assert w['entries']<1000000
            distinct=len({v for row in table for v in row})
            rows.append((matching(table,w)+special[k],distinct+special[k],len(table)+special[k],k,value))
    print('bounds',max(rows),max(r[1] for r in rows),w,'hist',Counter(row[0] for row in rows))
    return rows
if __name__=='__main__':
    for tag in ['021','402','513','604','615']:
        t=Router(tag)
        print(tag,t.d.visits)
        rows=analyze(t)
        Path(sys.argv[1],tag+'.json').write_text(json.dumps(rows))
    for j in range(1,6):
        k=1<<j
        assert matching([range(k)]*k,Counter())==k
        assert max(len({u^((z&i).bit_count()%2) for i in range(k)}) for u in range(k) for z in range(k))==2
