from inspect709 import *
from hashlib import sha256
import subprocess,re

def lit(i):
    if abs(i)==TRUE:return "true" if i>0 else "false"
    return f"x{i}" if i>0 else f"(not x{-i})"
def smt(y,B,F,D,K,k):
    ops=["(set-logic QF_FD)"]
    def put(line):ops.append(line)
    def declare(names):
        for n in names:put(f"(declare-const {n} Bool)")
    def rule(r):put(f"(assert {r})")
    def clause(l):return '(or '+' '.join(l)+')'
    def row(r):return clause(map(lit,r))
    gates={abs(a) for path,(a,b),n in K}
    callers={abs(t) for q in D.values() for t in q}
    available=set(y)-gates-callers
    read=defaultdict(set)
    for path,(a,b),n in K:
        if abs(b) in available:read[abs(b)].add(a)
    available&=read.keys()
    declare(lit(i) for i in sorted(y))
    for r in sorted(B):rule(row(r))
    from price_pruning import refuted
    choices=[(a,b,r) for r in sorted(F-B) for a,b in combinations(sorted(t for t in r if abs(t) in available),2) if abs(a)!=abs(b)]
    w=Work()
    old=refuted(sorted(B),[tuple(-t for t in r) for a,b,r in choices],w)
    left=refuted(sorted(F),[(a,-b) for a,b,r in choices],w)
    right=refuted(sorted(F),[(-a,b) for a,b,r in choices],w)
    bad={z for z,h,j,l in zip(choices,old,left,right) if h or j or l}
    print('rejected',len(bad),dict(w))
    opts=[]
    incident=defaultdict(list)
    cover=defaultdict(list)
    for r in sorted(F-B):
        for a,b in combinations(sorted(t for t in r if abs(t) in available),2):
            if abs(a)==abs(b) or (a,b,r) in bad:continue
            name=f"p{len(opts)}"
            opts.append((a,b,r))
            declare([name])
            for t in r:rule(clause([f"(not {name})",lit(-t)]))
            for i in (abs(a),abs(b)):incident[i].append(name)
            for key in [(a,b),(-a,-b)]:cover[tuple(sorted(key))].append(name)
    for i,names in sorted(incident.items()):
        declare([f"q{i}"])
        rule(f"(= q{i} {clause(names)})")
        if len(names)>1:rule("((_ at-most 1) "+' '.join(names)+")")
        rule(clause([f"(not q{i})"]+[lit(t) for t in sorted(read[i])]))
    for r in sorted(F):
        if TRUE in r or any(-i in r for i in r):continue
        terms=[lit(t) if abs(t) not in incident else f"(and {lit(t)} (not q{abs(t)}))" for t in r]
        for a,b in combinations(sorted(r),2):terms.extend(cover.get((a,b),[]))
        rule(clause(terms))
    rule(f"((_ at-least {k}) "+' '.join('p'+str(i) for i in range(len(opts)))+")")
    put("(check-sat)")
    put("(get-info :all-statistics)")
    put("(get-value ("+' '.join([lit(i) for i in sorted(y)]+[f'p{i}' for i in range(len(opts))])+"))")
    src=('\n'.join(ops)+'\n').encode()
    assert len(src)<2000000
    print('formula',k,len(available),len(opts),len(incident),len(src),sha256(src).hexdigest())
    return src,opts
def run(args,k):
    y,B,F,D,K=args
    src,opts=smt(*args,k)
    z=subprocess.run(['/opt/homebrew/bin/z3','-in','-smt2','rlimit=1000000','memory_max_size=144'],input=src,capture_output=True)
    text=z.stdout.decode()
    stats=dict(re.findall(r':(rlimit-count|sat-decisions|decisions|conflicts|sat-conflicts)\s+(\d+)',text))
    print("out",z.returncode,text.splitlines()[0],stats,z.stderr[:100])
    assert int(stats["rlimit-count"])<=4000000 and not z.stderr
    status=text.splitlines()[0]
    if status in ('unsat','unknown'):return status,None
    assert status=='sat' and z.returncode==0
    values={key:v=='true' for key,v in re.findall(r'\(([px]\d+)\s+(true|false)\)',text)}
    x={i:values[lit(i)] for i in y}
    sel=[p for i,p in enumerate(opts) if values[f'p{i}']]
    assert len(sel)>=k and valid(x,B)
    paired={abs(t) for a,b,r in sel for t in [a,b]}
    assert len(paired)==2*len(sel)
    first=toggle(x,{abs(a) for a,b,r in sel})
    sw={abs(i):abs(a) for a,b,r in sel for i in [a,b]}
    w=Work()
    universal(first,sw,F,w)
    assert not any(scope(q)&paired for q in D.values())
    assert all(not valid(x,[r]) for a,b,r in sel)
    print('sat',len(sel),len(paired),dict(w))
    return status,(x,sel)

if __name__=='__main__':
    args=get()[:5]
    for k in [40,36,34,32,31]:
        status,answer=run(args,k)
        if answer:
            x,s=answer
            print("cert",json.dumps([sorted(i for i in x if x[i]),s]))
            break
