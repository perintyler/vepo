"""Lift a row table through a unary extension in one creation order."""
from itertools import product,permutations
from historymutual_center_control import table,answer,ratio
from historymutual_raw_control import words


def extend(rows,parents):
    result=rows.copy()
    for x,y in parents:
        result[x]={x:0}
        if y is not None:
            result[x].update({c:t+1 for c,t in result[y].items()})
    return result


def observe(rows,v):
    seen=list(dict.fromkeys(v))
    top=[x for x in seen if all(y==x or x not in rows[y] for y in seen)]
    return top,answer(rows,v),answer(rows,top)


def cases(d,w):
    sites=sorted(set(w))
    new=list(range(100,100+d))
    for p in product(*[[None]+sites+new[:i] for i in range(d)]):
        e=list(zip(new,p))
        roots={x:x for x in sites}
        for x,y in e:
            roots[x]=roots.get(y)
        yield roots,extend(table(w,True),e),extend(table(w,False),e)


def probes(d,w,u):
    names=sorted(set(u))
    for roots,h,g in cases(d,w):
        for vals in permutations(roots,len(names)):
            rename=dict(zip(names,vals,strict=True))
            v=[rename[x] for x in u]
            top,a,b=observe(h,v)
            other,c,e=observe(g,v)
            assert top==other
            if len(top)>=2 and all(roots[x] is not None for x in top):
                assert all(x>=100 for x in top) and len(top)<=min(d,len(names))
            if a!=c:
                assert ratio([roots[x] for x in v],w)
            if b!=e:
                assert ratio([roots[x] for x in top],w)
            yield a!=c,b!=e


def run(where,build=False):
    n=raw=mx=0
    for d in range(3):
        for w in [[0,1],[0,0,1]]:
            for u in words:
                for a,b in probes(d,w,u):
                    n+=1
                    raw+=a
                    mx+=b
    assert 0<mx<raw<n
    print(n,"extensions and namings,",raw,"raw changes,",mx,"survivor changes")
