from cores933 import *
from hashlib import sha256
from itertools import product
import re,subprocess
E=Path(__file__).parent
exe=Path('/opt/homebrew/bin/z3')
assert sha256(exe.read_bytes()).hexdigest()=='c6a2d7cf5387b5c8352699952a3d9527351aeddc8df30284ab7fad0afde62a70'
w=Budget()
def ask(tag,ids,V,formula,expected='unsat'):
    w.charge('live',128)
    w.charge('calls',1,12)
    src=['(set-logic QF_FD)']
    src+=['(declare-const '+x+str(i)+' Bool)' for x in ids for i in sorted(V)]
    src+=['(assert '+f+')' for f in formula]+['(check-sat)','(get-info :all-statistics)']
    data=('\n'.join(src)+'\n').encode()
    assert len(data)<=2000000
    p=subprocess.run([str(exe),'-in','-smt2','rlimit=1000000','memory_max_size=192'],input=data,capture_output=True)
    text=p.stdout.decode()
    if p.returncode:raise RuntimeError(text[:300],p.stderr[:300])
    answer=text.splitlines()[0]
    used=int(re.search(r':rlimit-count\s+(\d+)',text)[1])
    print(json.dumps(dict(tag=tag,answer=answer,expected=expected,count=used,bytes=len(data),sha=sha256(data).hexdigest())),flush=True)
    assert used<=4000000 and answer in (expected,'unknown')

def op(s,*args):
    if not args:return 'true' if s=='and' else 'false'
    return '('+s+' '+' '.join(args)+')'
def bit(x,i):return x+str(i) if i>0 else op('not',x+str(-i))
def cnf(x,F):return [op('or',*(bit(x,i) for i in c)) for c in sorted(F)]
def saved(folder):return list(map(json.loads,(E.parent/folder/'main.log').read_text().splitlines()))

def main():
    _,a,b,F,obs,_=next(q for q in panels() if q[0]['both'])
    V=set(a)
    O={i for i in V if a[i]!=b[i]}
    assert len(O)==586
    dom=cnf('x',F|signed(obs,labels(a,obs)))+cnf('y',F|signed(obs,labels(b,obs)))
    violations=[bit(v,-lit(i,s)) for v,s in [('x',a),('y',b)] for i in sorted(O)]
    ask('opposed','xy',V,dom+[op('or',*violations)])
    B=sorted(saved('span939')[-1]['ids'])
    rows=saved('shared944')[:-1]
    groups=[B]+[list(t) for t in sorted(set(tuple(r['part']) for r in rows))]
    assert len(groups)==19 and sum(map(len,groups))==len(set().union(*groups))==114
    assert set().union(*groups)<=O
    def progress(i):return bit('z',-lit(i,a))
    bad=[op('xor',progress(g[0]),progress(i)) for g in groups for i in g[1:]]
    ask('global','z',V,cnf('z',F)+[op('or',*bad)])
    common=dom+cnf('z',F)
    budget=op('(_ at-most 3)',*(op('xor',bit(v,i),bit('z',i)) for i in sorted(V-O) for v in 'xy'))
    assert set((r['part'][0],r['sign']) for r in rows)==set(product([g[0] for g in groups[1:]],[-1,1]))
    paid=set()
    def occurs(i):
        assert i in V-O
        paid.add(i)
        return op('or',*(op('xor',bit(v,i),bit('z',i)) for v in 'xy'))
    for omit in [False,True]:
        bad=[]
        for r in rows:
            h=r['sign']
            vals=r['sets']
            if omit and r['part'][0]==155 and h==-1:vals=[]
            failures=[op('not',op('and',*(occurs(i) for i in support))) for support in vals]
            bad.append(op('and',bit('z',h*lit(B[0],a)),bit('z',-h*lit(r['part'][0],a)),*failures))
        ask('omit' if omit else 'supports','xyz',V,common+[budget,op('or',*bad)],'sat' if omit else 'unsat')
    for e,route in enumerate(saved('front945')[1:],1):
        candidates=[]
        for k in range(e+1):
            for pick in combinations(sorted(paid),k):
                other=set().union(*(r['part'] for r in rows if any(set(p)<=set(pick) for p in r['sets'])))
                candidates.append((114-len(other),pick,other))
        candidates.sort()
        (first,U,released),(second,_,_)=candidates[:2]
        assert first==route['v'] and second==route['second'] and list(U)==route['u'] and len(U)==e
        print(json.dumps(dict(e=e,first=first,second=second,count=len(candidates),paid=U)),flush=True)
        if first==route['peak']:continue
        assert first+1==second==route['peak']
        tied=set().union(*groups)-released
        D=O|set(U)
        base=common+[op('=',bit('x',i),bit('y',-i if i in D else i)) for i in sorted(V)]
        base+=[op('=',bit('z',i),bit('x',i)) for i in sorted(V-D)]
        base+=[bit('z',lit(i,a)) for i in sorted(tied)]
        step,=[set(s) for s in route['steps'] if tied&set(s)]
        assert tied<step<=D
        for action in [tied,step]:
            post=cnf('z',{toggled(c,action) for c in F})
            align=[op('=',bit('z',i),bit('x',i)) for i in sorted(action)]
            ask('cross'+str(e)+'-'+str(len(action)),'xyz',V,base+post+align,'sat' if action==step else 'unsat')
if __name__=='__main__':main()
