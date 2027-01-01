from pathlib import Path
from itertools import product
from collections import defaultdict
import json,sys
from effect_spectrum import Budget
from nearest_reduce import elimination_order
from repair_rules import holds,labels,valid,toggle
from attached_rules import TRUE
E=Path(__file__).parent

# All physical count, min size, min-size count, min churn, min-churn count
def plus(x,y):
    if x is None:return y
    n,a,b,c,d=x
    m,g,h,i,j=y
    return n+m,min(a,g),b+h if a==g else b if a<g else h,min(c,i),d+j if c==i else d if c<i else j

def times(x,y):
    n,a,b,c,d=x
    m,g,h,i,j=y
    return n*m,a+g,b*h,c+i,d*j

def put(w,z,k,value):
    if k not in z:w.charge('degree',1,2000000)
    value=plus(z.get(k),value)
    if value[0].bit_length()>8192:raise OverflowError('count')
    z[k]=value

def convolve(w,rows,hi):
    # Child tables account for disjoint eliminated sets at fixed separator.
    rows=sorted(rows,key=len)
    if not rows:return {0:(1,0,1,0,1)}
    z=rows[0]
    for table in rows[1:]:
        w.charge('pairs',len(z)*len(table))
        out={}
        for i,x in z.items():
            for j,y in table.items():
                if i+j<=hi:put(w,out,i+j,times(x,y))
        z=out
    return z

def match(A,V,terms):
    # Match the conjunction of signed literals relative to the older endpoint.
    bits={}
    for t in terms:
        i=abs(t)
        if i not in V:
            if not holds(A,t):return None
        else:
            flip=not holds(A,t)
            if bits.setdefault(i,flip)!=flip:return None
    return bits

def solve(A,C,F,K,L,H,w):
    V={i for i in A if A[i]!=C[i]}
    scopes=set()
    conditions=[]
    costA=costC=0
    for row in F:
        w.charge('input',len(row),2000000)
        bits=match(A,V,(-i for i in row))
        if bits is None:continue
        if not bits:return None
        conditions.append((bits,None))
        scopes.add(tuple(sorted(bits)))
    for _,row,n in K:
        w.charge('input',len(row),2000000)
        bits=match(A,V,row)
        if bits is None:continue
        if not bits:
            costA+=n
            continue
        conditions.append((bits,n))
        scopes.add(tuple(sorted(bits)))
    seq=elimination_order(scopes,set(),{i:i for i in V},w,0)
    assert set(seq)==V
    bit={i:1<<j for j,i in enumerate(seq)}
    buckets=defaultdict(list)
    tables=defaultdict(list)
    def owner(mask):return (mask&-mask).bit_length()-1 if mask else len(V)
    for bits,cost in conditions:
        mask=sum(bit[i] for i in bits)
        on=sum(bit[i] for i,b in bits.items() if b)
        buckets[owner(mask)].append((mask,on,cost))
    for j,i in enumerate(seq):
        local=buckets.pop(j,[])
        children=tables.pop(j,[])
        sep=0
        for mask,_,_ in local:sep|=mask
        for mask,_ in children:sep|=mask
        sep &= ~bit[i]
        width=sep.bit_count()
        w['width']=max(w['width'],width)
        if width>20:raise OverflowError('width')
        w.charge('assignment',2<<width,2000000)
        assert owner(sep)>j
        dest={}
        tables[owner(sep)].append((sep,dest))
        rest=sep
        while True:
            for d in range(2):
                w.charge('live',1)
                state=rest|(bit[i] if d else 0)
                size=delta=0
                w.charge('conditions',len(local))
                for mask,on,price in local:
                    active=state&mask==on
                    if price is None:
                        if active:break
                    else:
                        if active:size+=price
                        if active!=(on==0):delta+=price
                else:
                    w.charge('lookup',len(children))
                    choices=[]
                    for mask,child in children:
                        sub=child.get(state&mask)
                        if not sub:break
                        choices.append(sub)
                    else:
                        value=(1,size,1,delta,1)
                        for k,x in convolve(w,choices,H).items():
                            if k+d<=H:put(w,dest.setdefault(rest,{}),k+d,times(value,x))
            if not rest:break
            rest=(rest-1)&sep
        if not dest:return None
    total=convolve(w,[t[0] for mask,t in tables[len(V)]],H)
    answer=None
    for k,x in total.items():
        if L<=k<=H:answer=plus(answer,times(x,(1,costA,1,costC,1)))
    return answer

def case(key):
    def read(path):
        return next(z for z in map(json.loads,(E.parent/path).read_text().splitlines()) if z['key']==key)
    z=read('buffer881/data.log')
    proof=read('choose898/main.log')
    q=proof['size']['samples'][0]
    mid={i:i in q['selected'] for i in z['V']}
    j=q['split']
    A,C=[toggle(mid,{v for batch in steps for v in batch}) for steps in (q['steps'][:j],q['steps'][j:])]
    F=z['F']+proof['cuts']
    K=z['K']
    obs={i:g for i,(_,g,_) in enumerate(K)}
    assert all(valid(x,F) and labels(x,obs)==labels({i:i in b for i in x},obs) for x,b in zip([A,C],z['inputs']))
    d=sum(A[i]!=C[i] for i in A)
    assert d==proof['distance']
    return A,C,F,K,d//2,(d+1)//2,proof

if __name__=='__main__':
    key=int(sys.argv[1])
    A,C,F,K,L,H,proof=case(key)
    w=Budget()
    r=dict(key=key,work=w,visible=proof['volume'])
    try:
        ans=solve(A,C,F,K,L,H,w)
        r.update(answer=ans)
        assert ans[0]>=proof['volume']
        for i,t in [(1,'size'),(3,'old')]:
            assert ans[i]==proof[t]['answer'][0] and ans[i+1]>=proof[t]['answer'][1]
    except OverflowError as exc:r['error']=str(exc)
    print(json.dumps(r,sort_keys=True))
