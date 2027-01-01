from main711 import data
from effect_spectrum import EffectSpectrum,Budget
from effect_consensus import Layer
from collections import defaultdict,Counter
from pathlib import Path
import sys,ast

def masks(z,m,free,on,w):
    assert set(free).isdisjoint(on) and len(free)==len(set(free))<=12
    assert set(free)|set(on)<=set(range(m))
    allbits=(1<<(1<<len(free)))-1
    def stripe(i):
        step=1<<i
        return allbits//((1<<step)+1)<<step
    active={j:stripe(i) for i,j in enumerate(free)}
    active.update({j:allbits for j in on})
    literal=defaultdict(lambda:allbits)
    possible=allbits
    for j in range(m):
        choice=active.get(j,0)
        if j in z.signs:
            s=z.signs[j]
            literal[s]&=choice
            literal[-s]&=allbits^choice
        elif j in z.on:possible&=choice
        else:possible&=allbits^choice
    c=z.circuit
    table={0:{0:possible}}
    for p in c.live:
        w.charge("live",1)
        op,x,y,shift=c.proofs[p]
        row=table[p]={}
        def put(k,v):
            if v:
                if k not in row:w.charge('rows',1,2000000)
                row[k]=v|row.get(k,0)
        if op=='lit':
            for i,v in table[x.proof].items():
                put(i,v&literal[y])
        elif op=='add':
            for e in (x,y):
                for i,v in table[e.proof].items():put(i+e.shift-shift,v)
        else:
            w.charge('products',len(table[x.proof])*len(table[y.proof]))
            for i,v in table[x.proof].items():
                for k,r in table[y.proof].items():put(i+k,v&r)
    out={i+c.root.shift:v for i,v in table[c.root.proof].items() if v}
    assert sum(v.bit_count() for v in out.values())==sum(out.values()).bit_count()
    return out,active

def target(layer,bill,h,free,on,active,mask):
    base_h,base_bill=layer.score(on)
    states={(base_bill,base_h):mask}
    for j in free:
        out=Counter()
        for (b,k),v in states.items():
            u=v&active[j]
            if v^u:out[b,k]|=v^u
            if u:out[b+layer.prices[j],k+layer.total-2*layer.freq[j]]|=u
        states=out
    return states.get((bill,h),0)

def run(name):
    def read(folder,tag):
        lines=(Path(__file__).parent.parent/folder/(name+'.log')).read_text().splitlines()
        return [s for s in lines if s.startswith(tag)]
    args=data(name)
    z=EffectSpectrum(*args,delay=8)
    d=max(z.counts,key=z.counts.get)
    layer=Layer(z,d,[b for _,_,b in args[-1]])
    r=ast.literal_eval(read('rounded785','curve')[0].split(' ',2)[-1])
    lo,hi=max(zip(r,r[1:]),key=lambda t:t[1][0]-t[0][0])
    useful=read('exchange786','face')
    free=ast.literal_eval(useful[0].split('False ' if name=='double' else 'True ')[1].split(' {')[0])
    assert str(free) in useful[1]
    reference=[set(ast.literal_eval(s[s.index('['):s.index(']')+1]))-set(free) for s in read('exchange786','selected ')]
    assert reference[0]-reference[1]=={1459} and reference[1]-reference[0]=={1464}
    families=[]
    for q,on in zip((lo,hi),reference):
        w=Budget()
        out,active=masks(z,len(layer.freq),free,on,w)
        admitted=target(layer,*q,free,on,active,out[d])
        print('residual',name,q[0],free,dict(out),admitted,admitted.bit_count(),dict(w))
        assert admitted.bit_count()==(6 if name=='double' else 2)
        families.append(admitted)
    print('equal',families[0]==families[1])
    i,j=1459,1464
    u,v=layer.freq[i],layer.freq[j]
    assert 2*(v-u)==lo[1]-hi[1]
    print('unmatched',name,v-u,layer.total,(v-u)/layer.total,u/layer.total,v/layer.total)
    x,B,F,D,K=args
    support={abs(t) for k in [i,j] for t in K[k][1] if abs(t) in x}
    print('terms',[(k,K[k],z.signs.get(k)) for k in [i,j]],sorted((u,x[u]) for u in support))
    for key,rows in [('B',B),('F-B',F-B)]:
        hit=[sorted(q) for q in rows if support&set(map(abs,q))]
        print(key,len(hit),sorted(hit)[:24])
    print("incidence",[(j,k) for j,(_,k,b) in enumerate(K) if support&set(map(abs,k))][:32])
if __name__=='__main__':run(sys.argv[1])
