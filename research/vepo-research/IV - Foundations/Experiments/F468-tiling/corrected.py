from itertools import product,combinations
from functools import cache
units=0
def charge():
    global units
    assert units<500000
    units+=1

gadget=[sum(1<<(3*i+x) for i,x in enumerate((a,b,c))) for a,b,c in product(range(3),repeat=3)
        if (a==0)==(b==0) and (b==1)==(c==0)]
assert len(gadget)==8
states=[a|(b<<9) for a,b in product(gadget,repeat=2)]
free=[1,2,5,7,8,10,11,14,16,17]
u=(1<<64)-1
def vals(query):
    return sum(((x&query).bit_count()%2)<<i for i,x in enumerate(states))
def unsupported(q):
    return q&6 and q&384
probes={1<<x:vals(1<<x) for x in range(18)}
for a,b in combinations(free,2):
    q=(1<<a)|(1<<b)
    probes[q]=vals(q)

def refine(parts,v):
    out=[]
    for s in parts:
        t=s&v
        if t.bit_count()*2!=s.bit_count():return
        out.extend((t,s^t))
    return tuple(out)
def used(q):return q if q.bit_count()==2 else 0
def second(parts,mask,qs):
    charge()
    if parts[0].bit_count()==1:return ()
    for j,q in enumerate(qs):
        charge()
        if used(q)&mask:continue
        p=refine(parts,probes[q])
        if not p:continue
        sub=second(p,mask|used(q),qs[j+1:])
        if sub is not None:return (q,)+sub
    return None

def solve(allow):
    allq=[q for q in probes if allow or not unsupported(q)]
    qs=[q for q in allq if probes[q].bit_count()==32]
    def first(parts,mask,which,start):
        charge()
        # Relax the paired menu across second replies.
        for s in parts:
            ext=second((s,),mask,[q for q in allq if (probes[q]&s).bit_count()*2==s.bit_count()])
            if ext is None:break
        else:return which
        for j in range(start,len(qs)):
            charge()
            q=qs[j]
            if used(q)&mask:continue
            p=refine(parts,probes[q])
            if p:
                answer=first(p,mask|used(q),which+(q,),j+1)
                if answer is not None:return answer
        return None
    return first((u,),0,(),0)
print('balanced',[(tuple(i for i in range(18) if q>>i&1)) for q,v in probes.items() if v.bit_count()==32])
print('missing triangle',solve(False),units)
print('both triangles',solve(True),units)
print('charged incl replay',2*units)
