from collections import Counter
from pathlib import Path
import sys,itertools,json,random
C=Counter()
def count(k):
    C[k]+=1
    if k=='updates':assert C[k]<=1000000
    if k=='elim':assert C[k]<=500000
def vector(masks):
    return sum(w<<(12*j) for j,w in enumerate(masks))
def part(w,j):return w>>(12*j)&4095
class Span:
    def __init__(self,xs):
        self.row={}
        self.d=0
        for x in xs:
            y,r=self.reduce(x)
            if y:
                self.row[y.bit_length()-1]=(y,self.d)
                self.d+=1
    def reduce(self,x):
        s=0
        for k in sorted(self.row,reverse=True):
            if x>>k&1:
                count('elim')
                y,i=self.row[k]
                x^=y;s^=1<<i
        return x,s
    def decode(self,r):
        x=0
        for y,i in self.row.values():
            if r>>i&1:x^=y
        return x
def closure(xs):
    a=[0]
    for x in sorted(set(xs)):
        if x not in a:a+=[v^x for v in a]
    return a
def periods(domain,values):
    result=[]
    for h in domain:
        for u in domain:
            C['period_tests']+=1
            if values[u]!=values[u^h]:break
        else:result.append(h)
    return result
def construct(initial,events,f):
    cols=[]
    local=[]
    for j,b in enumerate(initial):
        ys=[part(x,j) for x in events]
        orbit=closure(ys)
        if len(orbit)==4096 and f is issue:
            h=full
        else:
            h=periods(orbit,{x:f(b^x) for x in orbit})
        basis=Span(h)
        local.append((len(orbit),len(h)))
        cols.append([basis.reduce(y)[0] for y in ys])
    reduced=[vector(col) for col in zip(*cols)]
    space=Span(reduced)
    transitions=[]
    for g in reduced:
        x,z=space.reduce(g)
        assert not x
        transitions.append(z)
    def report(state):
        v=space.decode(state)
        return tuple(f(b^part(v,j)) for j,b in enumerate(initial))
    return space,transitions,report,local
root=Path(__file__).parent.parent/'forks75'
setup=json.loads((root/'payload1.setup').read_text())
ledger=json.loads((root/'payload1.ledger').read_text())
table=setup['table']
def issue(w):return table[2*(w&63).bit_count()+(w>>6).bit_count()]
full=periods(range(4096),list(map(issue,range(4096))))
assert full==[0]
a,b,c=b'package p\nfunc f( func x 1 for func /*',b'\n*/ {/*',b'\n*/ int .) {}\n\nfunc g() {}\n'
model=a+b'@'*6+b+b'@'*6+c
def initial(e):
    r=next(x['response']['result']['structuredContent'] for x in ledger[1:] if x['request']['params']['arguments']['delta']==e['pin'])
    assert r['delta_id']==e['pin'] and r['digest']==e['after']
    data=r['content'].encode()
    assert all((x in (10,32) if y==64 else x==y) for x,y in zip(data,model,strict=True))
    bits=[int(x==10) for x,y in zip(data,model) if y==64]
    assert 2*sum(bits[:6])+sum(bits[6:])==e['state']
    return sum(x<<j for j,x in enumerate(bits))
bases=list(map(initial,setup['edges']))
assert len(set(bases))==32
rng=random.Random(76261219)
def scenario(tag,base,events,expected):
    sp,t,report,local=construct(base,events,issue)
    assert sp.d==expected,(tag,sp.d)
    raw=state=0
    decoder=0
    outputs=set()
    for i in [*range(len(t)),*reversed(range(len(t))),*[rng.randrange(len(t)) for _ in range(1000)]]:
        state^=t[i]
        raw^=events[i]
        assert state<1<<sp.d
        decoder+=state.bit_count()
        out=report(state)
        assert out==tuple(issue(b^part(raw,j)) for j,b in enumerate(base))
        outputs.add(out)
        count('updates')
    print(tag,'streams',len(base),'events',len(events),'rank',sp.d,'local sum',sum((a//b).bit_length()-1 for a,b in local),'transitions',len(t)*sp.d,'decode matrix',len(base)*12*sp.d,'xors',decoder,'observed vectors',len(outputs))
def generate(blocks):
    return [vector(((1<<q) if mask>>j&1 else 0) for j in range(32)) for mask in blocks for q in range(12)]
for trial in range(120):
    base=[rng.randrange(4) for _ in range(3)]
    values=[rng.randrange(3) for _ in range(4)]
    events=[vector(rng.randrange(4) for _ in base) for _ in range(rng.randrange(1,8))]
    space,t,report,_=construct(base,events,values.__getitem__)
    orbit=closure(events)
    labels={v:tuple(values[b^part(v,j)] for j,b in enumerate(base)) for v in orbit}
    kernel=periods(orbit,labels)
    assert (1<<space.d)*len(kernel)==len(orbit)
    for mask in range(1<<len(events)):
        x=y=0
        for j in range(len(events)):
            if mask>>j&1:
                x^=events[j];y^=t[j]
                count('updates')
        assert labels[x]==report(y)
print('small',dict(C))
all_bits=(1<<32)-1
scenario('shared',bases,generate([all_bits]),12)
scenario('four',bases,generate([255<<(8*j) for j in range(4)]),48)
scenario('overlap',bases,generate([((1<<j) | (1<<((j+1)%32))) for j in range(32)]),372)
scenario('independent',bases,generate([1<<j for j in range(32)]),384)
subset=[b for b in bases if issue(b)==table[-1] and b<2048]
assert all(issue(b^(1<<11))==issue(b) for b in subset)
events=[1<<(12*j+11) for j in range(len(subset))]
scenario('hidden',subset,events,0)
scenario('opened',subset,events+[vector(b^3 for b in subset)],len(subset)+1)
print('total',dict(C))

