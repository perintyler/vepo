from free818 import *
from powers817 import expand
E=Path(__file__).parent

def stripped(z,c,free,w):
    M,order,keep,blocks,m=c
    bits={v:1<<j for j,v in enumerate(z.names)}
    multiple=Counter(map(abs,z.signs.values()))
    assert all(multiple[abs(z.signs[j])]==1 for j in free)
    banned=sum(bits[abs(z.signs[j])] for j in free)
    shift=sum(z.signs[j]<0 for j in free)
    assert not z.root.bits&banned
    allowed={};alive={0};powers={}
    for p in order:
        op,x,y=z.nodes[p]
        if op=='power':
            base=tied=0
            for (a,b),masks in zip(x,blocks[p],strict=True):
                l=a in masks and not a&banned
                h=b in masks and not b&banned
                if not l and not h:break
                tied+=l and h
                base+=int(h and not l)*y
            else:
                powers[p]=base,tied,y
                alive.add(p)
        elif op=='add':
            allowed[p]=[e for e in keep[p] if not e.bits&banned and e.proof in alive]
            if allowed[p]:alive.add(p)
        elif x.proof in alive and y.proof in alive:alive.add(p)
    assert z.root.proof in alive
    order,uses=reachable(z,z.root,w,allowed)
    w['adjusted']=len(order)
    done={0:{0:1}}
    for p in order:
        op,x,y=z.nodes[p]
        row=done[p]={}
        def add(d,n):
            if d not in row:w.charge("states",1,2000000)
            row[d]=bounded(row.get(d,0)+n)
        if op=='power':
            base,tied,step=powers[p]
            if step==0:add(base,1<<tied)
            else:
                for i in range(tied+1):add(base+i*step,comb(tied,i))
            continue
        if op=='add':
            for e in allowed[p]:
                w.charge("extend",len(done[e.proof]))
                for d,n in done[e.proof].items():add(d+e.shift,n)
        else:
            left,right=done[x.proof],done[y.proof]
            w.charge("pairs",len(left)*len(right))
            for i,a in left.items():
                for j,b in right.items():add(i+j,a*b)
        for e in (allowed[p] if op=='add' else (x,y)):
            uses[e.proof]-=1
            if not uses[e.proof]:del done[e.proof]
    w["negative"]=shift
    result=expand(done[z.root.proof],len(free),w)
    return {d+z.root.shift-shift:n for d,n in result.items()}

def run(key,args,f,a,b):
    assert json.loads(json.dumps(key))==f['key']==a['key']==b['key']
    z=Direct(*args,delay=8 if key in ['double','greedy',((16,0),5)] else 2)
    c=compile_graph(z,Budget())
    target={int(d):n for d,(k,n) in f['by'].items() if int(d)-k==c[0]}
    out=dict(key=key,base=f['face'],discovery=b['work'])
    for tag,free in [('lower',a['low']),('exact',b['free'])]:
        w=Budget()
        try:
            assert stripped(z,c,free,w)==target
            out[tag]=w
        except OverflowError as e:out['unknown']=str(e)
    print(json.dumps(out,sort_keys=True))
def rows(folder):
    return [json.loads(l) for l in (E.parent/folder/'main.log').read_text().splitlines()]
if __name__=='__main__':
    for (key,args),f,a,b in zip(cases(),rows('face815'),rows('free818'),rows('mismatch820'),strict=True):
        gc.collect()
        run(key,args,f,a,b)
