from outs882 import *
from nearest_reduce import elimination_order

def orders(bits,ext,local,w):
    V=set(bits+ext)
    rows=[n|p|t for n,p,t in local]
    g={i:set() for i in V}
    for c in rows:
        w.charge('primal',len(c)**2,2000000)
        for i in c:g[i].update(c-{i})
    order=elimination_order(rows,set(),{i:i for i in V},w,0)
    elim=[i for i in order if i not in ext]
    def key(i):return -len(g[i]),i
    dfs=[]
    seen=set(ext)
    def visit(i):
        if i in seen:return
        seen.add(i)
        dfs.append(i)
        for j in sorted(g[i],key=key):visit(j)
    degree=sorted(bits,key=key)
    for i in degree:visit(i)
    for tag,seq in zip(['natural','degree','min','reverse','dfs'],[bits,degree,elim,elim[::-1],dfs]):
        assert sorted(seq)==bits
        past=set()
        width=0
        for i in seq+ext:
            past.add(i)
            w.charge('front',sum(len(g[v])+1 for v in past))
            width=max(width,sum(bool(g[v]-past) for v in past))
        yield tag,seq,width

def stats(dd,root):
    table={0:0,1:1}
    def count(v,start):
        j,a,b=dd.nodes[v]
        if v not in table:
            dd.work.charge('count',1)
            table[v]=count(a,j+1)+count(b,j+1)
        return table[v]<<(j-start)
    return count(root,0),len(table)-2

def attempt(seq,local,W,cap,out):
    w=out['work']=Budget()
    dd=Image.__new__(Image)
    try:
        dd.__init__(seq,local,W,cap,w)
        out['cuts']=len(list(dd.exclusions()))
    except OverflowError as exc:
        out['unknown']=str(exc)
        out['at']='extract' if w['exclusion'] else 'image' if hasattr(dd,'legal') else 'static'
    if hasattr(dd,'legal'):
        out.update(static=stats(dd,dd.legal),layers=[stats(dd,n) for n in dd.layers])
    out['allocated']=len(dd.nodes)
    return dd

if __name__=='__main__':
    for z,A,C,H,K,a,r in specs():
        if r['stage']=='done':continue
        w=Budget()
        G,_,W,pins,jobs=groups(A,C,H,r['peak'],w)
        for sign,bits,local,ext in jobs:
            if len(bits)<=12 and len(bits)+len(ext)<=16:continue
            counts={}
            for tag,seq,width in orders(bits,ext,local,w):
                gc.collect()
                out=dict(key=z['key'],sign=sign,tag=tag,width=width,cap=r['peak'],max_weight=max(W.values()),order_work=dict(w))
                dd=attempt(seq,local,W,r['peak'],out)
                if 'static' in out:
                    for i,(n,size) in enumerate([out['static']]+out['layers']):
                        assert counts.setdefault(i,n)==n
                print(json.dumps(out,sort_keys=True),flush=True)
                del dd
