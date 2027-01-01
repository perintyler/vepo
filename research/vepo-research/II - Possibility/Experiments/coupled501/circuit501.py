from collections import Counter,defaultdict
from functools import cache
from spelling_cost import Work, bits
from spelling_files import FileDictionary,FileCosts,providers,assemble,contributions
from spelling_source import recover_files, read_snapshot, REFS, require, sha256
import re,random

def recover():
    ds,last=recover_files()
    flags,pairs,stable=contributions(ds)
    by=[]
    for (hashes,_),ref in zip(ds,REFS,strict=True):
        files=read_snapshot(ref)
        assert hashes=={p:sha256(a).hexdigest() for p,a in files.items()}
        by.append({p:Counter(re.findall(rb'\b([a-zA-Z_]\w*)[ \t]*\(',a)) for p,a in files.items()})
    old,new=by
    fixed=Counter()
    for p,c in old.items():
        if p not in flags:
            assert c==new[p]
            fixed.update(c)
    profiles=[(old.get(p,Counter()),new.get(p,Counter())) for p in flags]
    values=defaultdict(dict)
    for k,v in fixed.items():values[k][0]=v
    for i,(a,b) in enumerate(profiles):
        for k in sorted(a.keys() | b.keys()):
            row=values[k]
            row[0]=row.get(0,0)+a[k]
            if a[k]!=b[k]:row[1<<i]=b[k]-a[k]
    assert sum(r[0] for r in values.values())==65205
    assert all(sum(r.values())==last[len(k)][k] for k,r in values.items())
    assert sum(sum(r.values()) for r in values.values())==90541
    return pairs,stable,values

def models(pairs,stable,values,w):
    fixed,clauses=providers(pairs,stable)
    allkeys=fixed|clauses.keys()
    for n in sorted(set(map(len,allkeys))):
        lo={k for k in fixed if len(k)==n}
        hi={k for k in allkeys if len(k)==n}
        profile={k:1 for k in values if len(k)==n}
        t=FileDictionary(n,lo,hi,profile,w)
        yield t,FileCosts(t,clauses,w)

def graph(t,m,w):
    g={}
    def visit(d,r):
        if not r or not d or (d,r) in g:return
        w.charge('nodes',1,400000)
        choices={}
        for j,col in enumerate(t.columns):
            w.charge('class_scan',len(col))
            ch=tuple((d&p,r&p) for p in col.values() if d&p and r&p)
            if not ch:
                choices={():j}
                break
            if ch!=((d,r),):
                choices.setdefault(ch,j)
        assert choices
        w.charge('options',len(choices),2000000)
        for ch in choices:
            w.charge('arcs',len(ch),2000000)
            for a,b in ch:visit(a,b)
        g[d,r]=[(j,ch) for ch,j in choices.items()]
    for col,groups in zip(t.columns,m.details,strict=True):
        for byte,_,_,states in groups:
            r=col[byte]&t.sample
            for d in sorted(set(states.values())):visit(d,r&~d)
    return g

def profile(t,values,x):
    return {s:sum(v for i,v in values[s].items() if not i or i&x) for s in t.profile}

def evaluate(t,g,counts,w,static=None):
    weights={t.index[s]:v for s,v in counts.items()}
    def weight(mask):
        w.charge('mass',mask.bit_count())
        return sum(weights.get(k,0) for k in bits(mask))
    val,policy={},{}
    for state,opts in g.items():
        w.charge('eval',len(opts))
        score,j=min((sum(val[q] for q in ch),j) for j,ch in opts if static is None or static[state]==j)
        val[state]=weight(state[1])+score
        policy[state]=j
    def root(d):
        if not d:return 0,None
        return sum(counts.values())+(t.n-1)*weight(d)+min(
            sum(val[d&p,t.sample&p&~d] for p in col.values() if d&p and t.sample&p&~d)
            for col in t.columns),0
    return policy,root

def execute(t,d,policy,j,s):
    r=t.sample&~d
    used=0
    while d and used.bit_count()<t.n:
        if j is None:j=policy[d,r] if r else next(i for i in range(t.n) if not used>>i&1)
        assert not used>>j&1
        used|=1<<j
        part=t.columns[j].get(s[j],0)
        d&=part
        r&=part
        j=None
    return bool(d),used.bit_count()

def run():
    pairs,stable,v=recover()
    assert len(pairs)==151
    rng=random.Random(501)
    masks=[0,(1<<151)-1]+[rng.getrandbits(151) for _ in range(8)]
    totals=[[0,0,0] for _ in masks]
    w,oracle=Work(),Work()
    union=joint=rows=0
    reasons=[]
    for t,m in models(pairs,stable,v,w):
        scoped={t.index[s]:sum(v[s]) for s in t.profile}
        for col,groups in zip(t.columns,m.details,strict=True):
            for byte,scope,_,states in groups:
                r=col[byte]&t.sample
                for b in bits(r):scope|=scoped[b]
                union=max(union,scope.bit_count())
                joint+=1<<scope.bit_count()
                rows+=len(set(states.values()))
        g=graph(t,m,w)
        newpol,_=evaluate(t,g,profile(t,v,-1),w)
        for k,x in enumerate(masks):
            d=t.encode({s for s in assemble(pairs,stable,x) if len(s)==t.n})
            count=profile(t,v,x)
            q=FileDictionary(t.n,{s for s in t.words if t.index[s]&d},set(),{s:z for s,z in count.items() if z},oracle)
            target,j=min((cost,j) for j,cost in enumerate(q.direct(q.old)))
            target+=q.mass if d else 0
            pol,f=evaluate(t,g,count,w)
            _,h=evaluate(t,g,count,w,newpol)
            exact=f(d)[0]
            transfer=h(d)[0]
            assert exact==target<=transfer
            result=0
            for s,z in count.items():
                ok,hops=execute(t,d,pol,j,s)
                assert ok==bool(d&t.index[s])
                result+=hops*z
            assert result==target
            totals[k][0]+=exact
            totals[k][1]+=transfer
            totals[k][2]+=transfer>exact
            if transfer>exact:reasons.append((t.n,k,transfer-exact))
    print('joint',union,joint,'keysets',rows)
    print('costs',totals)
    print('loss',len(reasons),sorted(reasons,key=lambda a:-a[-1])[:15])
    print('construct',dict(w),'scalar',dict(oracle))
if __name__=='__main__':run()
