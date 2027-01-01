from collections import Counter,defaultdict
from functools import cache
from fractions import Fraction
from pathlib import Path
from hashlib import sha256
import ctypes as c
from tempfile import TemporaryDirectory
import subprocess,sys,random
from joint_profile import models
from joint_plan import pinned,choose,SCALE
from file_index import catalog,Policy,emit
from spelling_cost import Work,bits
from spelling_files import assemble
from spelling_source import require

def runtime(count,limit):
    source=Path('research/possibility/file_index.h').read_text()
    body=source[source.index('static int holds'):source.index('static unsigned best')]
    body+=source[source.index('int selected'):source.index('uint32_t weighted')]
    body+=source[source.index('int measured'):]
    body=body.replace('s->flags[u >> 1]','bit_at(s, u >> 1)').replace('s->flags[flag[t]]','bit_at(s, flag[t])')
    return (f'#define FILE_COUNT {count}\n#define FILE_KEY_LIMIT {limit}\n'+
        Path(__file__).with_name('budget.h').read_text()+body)

def changes(gains,roots,curve):
    schedule=defaultdict(list)
    for k,(target,pool) in enumerate(curve):
        total,plan=choose(gains,roots,pool)
        assert total==target
        for n,rule in plan.items():
            if not schedule[n] or schedule[n][-1][1]!=rule:schedule[n].append((k,rule))
    return schedule

def cases(m,j,flag,on):
    b=0 if flag is None else 1<<flag
    t=m.table
    for byte,scope,_,masks in m.details[j]:
        groups=defaultdict(list)
        for x,d in masks.items():
            if b&scope and bool(b&x)!=bool(on):continue
            groups[d].append(x|b*on)
        yield byte,scope,groups

def weighted(m,scope,xs,rows,w):
    out={}
    for b in bits(rows):
        z=m.weights[b]
        val=(z[0]+sum(z.values()))*len(xs)
        w.charge('dot',len(xs)*scope.bit_count()+len(z))
        for i in bits(scope):
            if i in z:val+=z[i]*(2*sum(bool(x&i) for x in xs)-len(xs))
        out[b]=val
    return out

def train(m,d,r,scope,xs,w):
    t=m.table
    t.policy={}
    if not d or not r:return 0
    val=weighted(m,scope,xs,r,w)
    def solve(q):
        if q not in t.policy:
            choices=m.choices(q)
            w.charge('train',len(choices))
            cost,j=min((sum(solve(y) for y in children),j) for j,children in choices)
            t.policy[q]=cost+sum(val[b] for b in bits(q[1])),j
        return t.policy[q][0]
    return Fraction(solve((d,r)),2<<scope.bit_count())

def build(pairs,stable,v,base,gains,roots,curve,w):
    count=len(pairs)
    ms={m.table.n:m for m in models(pairs,stable,v,w)}
    tables={n:m.table for n,m in ms.items()}
    plan=changes(gains,roots,curve)
    a=defaultdict(list)
    policy=Policy(w)
    words=catalog(a,tables,ms)
    expected=[Fraction(0) for _ in curve]
    for n in range(max(ms)+1):
        a['roots'].append(len(a['start']))
        if n not in ms:continue
        t,m=tables[n],ms[n]
        for u,(k,(flag,j0,j1)) in enumerate(plan[n]):
            a['start'].append(k)
            a['feature'].append(count if flag is None else flag)
            a['branch'].append(len(a['rootpos']))
            price=m.mandatory()
            for on,j in enumerate([j0] if flag is None else [j0,j1]):
                a['rootpos'].append(j)
                a['first'].append(len(a['label']))
                free=((1<<n)-1)^(1<<j)
                for byte,scope,groups in cases(m,j,flag,on):
                    part=t.columns[j][byte]
                    a['label'].append(byte)
                    a['posting'].append(len(a['member']))
                    a['member'].extend(i for i,b in enumerate(words[n]) if b&part)
                    b=0 if flag is None else 1<<flag
                    values={}
                    for d,xs in groups.items():
                        r=t.sample&part&~d
                        price+=train(m,d,r,scope|b,xs,w)
                        q=policy.build(t,d,r,free)
                        policy.verify(t,d,r,free,q)
                        for x in xs:values[x&~b]=q
                    assert len(values)==1<<(scope&~b).bit_count()
                    a['program'].append(policy.dispatch(scope&~b,values))
            stop=plan[n][u+1][0] if u+1<len(plan[n]) else len(curve)
            for x in range(k,stop):expected[x]+=price
    assert expected==[base-Fraction(z,SCALE) for z,_ in curve]
    a['roots'].append(len(a['start']))
    a['first'].append(len(a['label']))
    a['posting'].append(len(a['member']))
    policy.finish(a)
    for key in ('literal','nextid','flag','lo','hi','testbyte'):a.setdefault(key,[])
    limit=max(map(len,words.values()))
    assert 0<count<=255 and 0<limit<65536
    src,size=emit(a,runtime=runtime(count,limit))
    print('costs',expected[0],expected[5] if len(curve)>5 else '-',expected[-1])
    print('size',size,'rules',len(a['start']),len(a['rootpos']),dict(w))
    return src,size,ms,plan,expected

if __name__=='__main__':
    w=Work()
    paths,*data=pinned(w)
    print('proof',dict(w))
    src,size,ms,plan,expected=build(*data,Work())
    print('sha',sha256(src.encode()).hexdigest())
