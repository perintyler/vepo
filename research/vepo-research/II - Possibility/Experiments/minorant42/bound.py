from align import *
from collections import Counter

class Budget(Counter):
    def step(self,r,n,columns=0,saved=0):
        self['rows']+=r
        self['words']+=r*((n+63)//64)
        self['columns']+=columns*(n+1)
        self['peak']=max(self['peak'],saved*((n+8)//8))
        assert self['rows']<=1600000 and self['words']<=200000000 and self['columns']<=90000000 and self['peak']<=96*1024**2, self

def reverse(sites):
    return [(bit,[w[::-1] for w in words]) for bit,words in reversed(sites)]

def end(r,n):
    return r[0]+n-r[1].bit_count()-r[2].bit_count()

def connect(x,y,n):
    u=end(y,n)+x[0]
    best=u
    for a,b,c,d in zip(unpack(x[1],n),unpack(x[2],n),unpack(y[1],n)[::-1],unpack(y[2],n)[::-1]):
        u+=c+d-a-b
        if u<best: best=u
    return best

def shifted(r,c):
    return (r[0]-c,r[1],r[2])

def advance(r,w,m,full):
    for c in w:
        r=step(r,m.get(c,0),full)[0]
    return r

def sweep(sites,t,active,costs,budget):
    n=len(t)
    h=sum(bool(bit) for bit,_ in sites)
    a=sum(bool(bit&active) for bit,_ in sites)
    r=sum(len(w) for _,words in sites for w in words)
    budget.step(2*r,n,2*(h+a),2*(a+len(set(t)))+16)
    full=(1<<n)-1
    back={}
    m=matches(t[::-1])
    row=(0,0,0)
    for bit,words in reverse(sites):
        if bit&active: back[bit]=row
        arms=[advance(row,w,m,full) for w in words]
        row=join(*arms,n)[0] if bit else arms[0]
    pivot=end(row,n)
    row=(0,0,0)
    m=matches(t)
    for bit,words in sites:
        arms=[advance(row,w,m,full) for w in words]
        if bit&active:
            price=tuple(connect(w,back[bit],n)-pivot for w in arms)
            assert min(price)==0
            costs[bit]=price
            arms=[shifted(w,c) for w,c in zip(arms,price)]
        row=join(*arms,n)[0] if bit else arms[0]
    assert end(row,n)==pivot
    return pivot

def recover(sites,t,active,k,budget):
    terms=[(0,[words[bool(k&bit)]]) if bit&active else (bit,words) for bit,words in sites]
    r=sum(len(w) for _,words in terms for w in words)
    h=sum(bool(bit) for bit,_ in terms)
    budget.step(r,len(t),h,r+h+len(set(t))+16)
    return nearest(terms,matches(t),len(t))

def optimize(n,rules,costs,pivot,work):
    from closure import ranked
    gains=[0]*n
    for bit,(a,b) in costs.items():
        gains[bit.bit_length()-1]=a-b
        pivot+=a
    (s,k),=ranked(gains,rules,work=work)
    return pivot-s,k
