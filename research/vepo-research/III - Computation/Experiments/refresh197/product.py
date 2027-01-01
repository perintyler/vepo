import itertools,sys,subprocess,hashlib
from pathlib import Path
from collections import Counter,defaultdict
from functools import cache
root=Path(sys.argv[1])
table=(root/'table').read_bytes()
assert hashlib.sha256(table).hexdigest()=='0d2b1b95fee23e2bfd412923123c5fbe1cd863ccfb962fd0b73c498dd671f076'
rows=[[tuple(map(int,x.split(b','))) for x in r.split(b';')[:-1]] for r in table.splitlines()]
work=Counter()
def step(q,c):
    assert work['all']<5000000
    work['all']+=1
    work[phase]+=1
    return rows[c][q+(165 if q>=165 else 0)+((129 if q>=165 else 165) if c==0 else 0)]
import re
from collections import deque
go,=(Path.home()/'.cargo/registry/src').glob('*/tree-sitter-go-0.23.4/src/parser.c')
assert hashlib.sha256(go.read_bytes()).hexdigest()=='3e412fb341a5ccb20455b34a8e3c1068cc064bd044146255fd47442458f5d575'
lex=go.read_text().split('static const TSLexMode ts_lex_modes[STATE_COUNT] = {')[1].split('};')[0]
fields=re.findall(r'\.lex_state = (\d+)',lex)
assert len(fields)==1425
starts=set(map(int,fields))|{0}
assert max(starts)<165
phase='step'
D=[[step(q,c) for c in range(128)] for q in range(165)]
skips={n for row in D for n,s,m,v,r in row if s}
print('starts',sorted(starts),'skips',sorted(skips))
Z=sorted(starts|skips)
numeric={86,87,88,89}
print('entry marks',sorted({(q,D[q][c][3]) for q in Z for c in range(128) if D[q][c][2]}))
assert all(D[q][c][3] not in numeric for q in Z for c in range(128))
assert all(D[n][0][3] not in numeric for row in D for n in [row[0][0]] if n>=0)
# Pairs of states at any common data boundary since token start.
pred={(i,j):None for i in Z for j in Z if i<=j}
Q=deque(pred)
checked=0
while Q:
    i,j=Q.popleft()
    for c in range(128):
        checked+=1
        assert checked<=4500000
        a,s,m,v,_=D[i][c]
        b,t,o,w,_=D[j][c]
        if v!=w and v in numeric and w in numeric:
            print('counterexample',i,j,c)
            p=i,j
            while pred[p]:
                print(pred[p]);p=pred[p][0]
            print('root',p);raise AssertionError
        if min(a,b)<0 or (c and (s or t)):continue
        nxt=min(a,b),max(a,b)
        if nxt not in pred:pred[nxt]=((i,j),c);Q.append(nxt)
print('reachable',len(pred),'checked',checked,work)

# Check any path following a numeric mark for a later skip.
post={a for row in D for a,s,m,v,r in row if v in numeric and a>=0}
assert all(not s for row in D for a,s,m,v,r in row if v in numeric)
todo=list(post)
while todo:
    q=todo.pop()
    for a,s,m,v,r in D[q]:
        assert not s
        if a>=0 and a not in post:
            post.add(a)
            todo.append(a)
print('post states',sorted(post))

assert all(step(q,c)[3] not in numeric for q in range(165,294) for c in range(128))
