import json
from pathlib import Path
from functools import cache
@cache
def load(m):
    return json.loads(Path(__file__).with_name(m+'.json').read_bytes())
S={'x':3,'y':12,'b':15}
R=(5,5,6,9,10,10)
def bits(a):return [i for i in range(6) if a>>i&1]
def control(mode,send,pack,log,count):
    obj=load(mode)
    u=[63]*count
    m=[0]*count
    n=[0]*count
    a=[0]*count
    for t,j in enumerate(obj['word']):
        Q=[]
        for g in range(count):
            log['lookup']+=1
            key=f'{t},{u[g]},{n[g]},{m[g]}'
            if key not in obj['table']:continue
            f,b=obj['table'][key]
            assert f or b
            assert not f&~u[g] and not b&~(n[g]&~m[g]&S[j])
            Q.extend(6*g+i for i in bits(f))
            for x in bits(b):
                Q.append(6*g+next(i for i in bits(a[g]) if R[i]>>x&1))
            u[g]^=f
        if not Q:continue
        assert len(set(Q))==len(Q)
        live=pack(Q) if j=='b' else send(int(j=='y'),Q)
        for k in live:
            g,i=divmod(k,6)
            a[g]|=1<<i
            n[g]|=R[i]
            m[g]|=S[j]&R[i]
    assert not any(u) and n==m

