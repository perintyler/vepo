from pathlib import Path
from functools import cache
import json
@cache
def load():
    return json.loads(Path(__file__).with_name('program.json').read_bytes())
ROWS=(5,5,6,9,10,10)
def union(rows):
    z=0
    for x in rows:z|=x
    return z
def idx(m):
    return [i for i in range(6) if m>>i&1]
def control(mode,send,log):
    prog=load()
    def drive(groups):
        u=[63,63]; a=[0,0]; m=[0,0]; n=[0,0]
        y=0
        for t in range(6):
            work=[]
            side=None
            for g in groups:
                if t==0:
                    j,s,b=0,32 if g==0 or mode=='split' else 34,0
                elif special and g==1 and mode!='split':
                    j=side
                    s=u[g] if j==1 and not y else 0
                    b=n[g]&12&~m[g] if j==1 and y==1 else 0
                else:
                    key=','.join(map(str,(t,u[g],n[g],m[g],min(y,2) if special else -1)))
                    j,s,b=prog[key]
                    log['lookups']+=1
                assert j in (0,1) and (side is None or j==side)
                side=j
                assert not s&~u[g] and not b&~(n[g]&~m[g]&(3 if j==0 else 12))
                q=idx(s)
                for x in (1,2,4,8):
                    if b&x:q.append(next(i for i in idx(a[g]) if ROWS[i]&x))
                work.extend(i+6*g for i in q)
                u[g]^=s
            log['steps']+=len(groups)
            live=send(side,work) if work else []
            for row in live:
                g,i=divmod(row,6)
                a[g]|=1<<i
                m[g]|=ROWS[i]&(3 if side==0 else 12)
                n[g]|=ROWS[i]
            if t==0:
                special=(mode=='switch' and not a[0] and a[1]==34) or (mode=='split' and not a[groups[0]])
                log['switches']+=int(special)
            y+=side
        for g in groups:assert u[g]==0 and not n[g]&~m[g]
    if mode=='split':
        drive([0]);drive([1])
    else:drive([0,1])

