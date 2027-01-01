import ast,hashlib,subprocess,re,math
from fractions import Fraction
from pathlib import Path

def matrix():
    path=Path(__file__).parent.parent/'pool507'
    file=path/'EVIDENCE.sha256'
    assert hashlib.sha256(file.read_bytes()).hexdigest()=='30713fd3a0d8d99c0e9b1ae76d356546c806537fd07ec11053cd9bc5406b9618'
    data=(path/'main.log').read_bytes()
    assert hashlib.sha256(data).hexdigest()+'  main.log' in file.read_text()
    rows=[]
    for r in data.decode().splitlines():
        if r.startswith('row '):
            pairs=dict(ast.literal_eval(r.split(' ',2)[2]))
            rows.append([pairs.get(i,0) for i in range(151)])
    return rows

def order(rows):
    top=[0]*len(rows)
    seq=[]
    while True:
        delta,j=max((sum(max(0,g-p) for g,p in zip(col,top)),-i) for i,col in enumerate(zip(*rows)))
        if not delta:break
        seq.append((-j,delta,top))
        top=[max(y,r[-j]) for y,r in zip(top,rows)]
    return seq

def certify(rows,seq,chain=True):
    lines=['(set-logic QF_LRA)']
    def add(x):lines.append('(assert '+x+')')
    def total(xs):return '(+ 0 '+' '.join(xs)+')'
    names=[]
    def var():
        name='x'+str(len(names))
        names.append(name)
        lines.append('(declare-const '+name+' Real)')
        return name
    old=[]
    prices=[]
    for k,(col,d,top) in enumerate(seq):
        chosen=[t[0] for t in seq[:k+1]]
        lo=[sorted([r[j] for j in chosen]+[0])[-2] for r in rows]
        p=[]
        for i,(a,b) in enumerate(zip(lo,top)):
            assert 0<=a<=b
            name=var() if a<b else str(a)
            p.append(name)
            if a<b:add(f'(<= {a} {name} {b})')
            if chain and old:add(f'(<= {old[i]} {name})')
        add(f'(= {total(p)} {sum(top)-d*k})')
        for c in zip(*rows):
            if sum(max(0,x-y) for x,y in zip(c,lo))<=d:continue
            terms=[]
            for x,y,a,b in zip(c,p,lo,top):
                if x<=a:continue
                diff=f'(- {x} {y})'
                if x>=b:terms.append(diff)
                else:
                    u=var()
                    add(f'(>= {u} 0)')
                    add(f'(>= {u} {diff})')
                    terms.append(u)
            add(f'(<= {total(terms)} {d})')
        prices.append(p)
        old=p
    lines.append('(check-sat)')
    if names:lines.append('(get-value ('+' '.join(names)+'))')
    problem='\n'.join(lines)+'\n'
    z=subprocess.run(['z3','-in','rlimit=5000000','memory_max_size=256'],input=problem,text=True,capture_output=True)
    result=z.stdout.splitlines()[0]
    print('LP',chain,len(prices),len(names),len(lines),len(problem),result)
    if result!='sat':
        assert result in ('unsat','unknown')
        return None
    vals={}
    for name,a,b in re.findall(r'\b(x\d+)\s+(?:\(/ )?([0-9.]+)(?: ([0-9.]+))?',z.stdout):
        vals[name]=Fraction(a)/Fraction(b or 1)
    assert len(vals)==len(names)
    return [[vals[x] if x.startswith('x') else Fraction(x) for x in p] for p in prices]
def verify(rows,seq,prices,chain):
    den=math.lcm(*(a.denominator for p in prices for a in p))
    now=[0]*len(rows)
    prev=now
    changed=0
    print('integer unit',den)
    for k,((j,delta,_),p) in enumerate(zip(seq,prices,strict=True)):
        q=[int(a*den) for a in p]
        assert len(q)==len(rows) and min(q)>=0
        assert sum(q)==den*(sum(now)-k*delta)
        assert max(sum(max(0,x*den-y) for x,y in zip(col,q)) for col in zip(*rows))<=den*delta
        after=[max(r[j],y) for r,y in zip(rows,now)]
        assert sum(after)-sum(now)==delta
        assert not chain or all(x>=y for x,y in zip(q,prev))
        dif=[(i,x-y) for i,(x,y) in enumerate(zip(q,prev)) if x!=y]
        print('step',j,delta,dif)
        changed+=len(dif)
        prev,now=q,after
    assert now==list(map(max,rows))
    print('ok',len(seq),changed,sum(now),len(rows)*len(rows[0])*len(seq))
if __name__=='__main__':
    rows=matrix()
    seq=order(rows)
    for chain in [True,False]:
        prices=certify(rows,seq,chain)
        if prices is not None:
            verify(rows,seq,prices,chain)
            break
