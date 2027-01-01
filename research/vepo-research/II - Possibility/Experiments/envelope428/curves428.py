from param427 import *

def star(A,B,L):
    slots=[[] for _ in range(len(A)+len(B)-1)]
    for i,a in enumerate(A):
        for j,b in enumerate(B):
            L.charge("pairs",1)
            L.charge("input",len(a)+len(b))
            slots[i+j].extend(plus(a,b))
    return [hull(row) for row in slots]

def per_length(t,L):
    rows=[[] for _ in range(1+t.opt.bit_count())]
    for terms in t.roots:
        v=[t.mass]
        mask=t.opt
        for m,values in terms:
            mask^=m
            cls=[[] for _ in range(m.bit_count()+1)]
            for x,H in values.items():
                cls[((x^t.old)&m).bit_count()].extend(H)
            v=star(v,list(map(hull,cls)),L)
        if mask:v=star(v,[Z]*(1+mask.bit_count()),L)
        for r,u in zip(rows,v,strict=True):r.extend(u)
    if not t.fixed:
        rows[t.old.bit_count()].append((0,0))
    return list(map(hull,rows))

def balanced(parts,L):
    parts=list(parts)
    while len(parts)>1:
        parts=[star(a,b,L) for a,b in zip(parts[::2],parts[1::2])]+(parts[-1:] if len(parts)%2 else [])
    return parts[0]

def diff(f,g,t):
    u=t.denominator-t.numerator
    return Fraction(evaluate(f,u,t.numerator)-evaluate(g,u,t.numerator),t.denominator)
def compare(V,U):
    missed=[]
    robust=[]
    diagonal=[]
    for i,(f,g) in enumerate(zip(V,U,strict=True)):
        a,b=diff(f,g,Fraction(0)),diff(f,g,Fraction(1))
        peak,t=max((diff(f,g,r),r) for r in [Fraction(0),Fraction(1),*knots(f)])
        assert min(a,b)>=0
        if peak>max(a,b):missed.append((peak-max(a,b),i,t,a,b))
        robust.append((peak,i,t))
        diagonal.append((diff(f,g,Fraction(i,len(U)-1)),i))
    print("endpoints",*[max((diff(f,g,Fraction(x)),i) for i,(f,g) in enumerate(zip(V,U))) for x in [0,1]])
    print("max",max(robust),"diagonal",max(diagonal),"missed",len(missed),max(missed,default=None))
    print("new tied",sum(peak==287 for peak,i,t in robust))
    return max(robust)

if __name__=="__main__":
    ts,order,L=load()
    prefix=prefixes(ts,order,L)
    parts=[per_length(t,L) for t in ts.values()]
    print("lengths",max(len(f) for v in parts for f in v),dict(L))
    glob=Work()
    best=balanced(parts,glob)
    print("achieved",max(map(len,best)),sum(map(len,best)),len(set(chain.from_iterable(map(knots,best)))),dict(glob))
    compare(prefix,best)
