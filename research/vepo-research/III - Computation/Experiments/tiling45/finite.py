import sys, re, hashlib, itertools as it, ast
from collections import defaultdict
from pathlib import Path
left=200000
def pay(n):
    global left
    assert n<=left
    left-=n
source=Path(sys.argv[1]).read_bytes()
print(sys.version)
digest=hashlib.sha256(source).hexdigest()
assert digest=='3e1c03abe71d6859f48db911d67c6d3598d05ed6d68166ecae1a1ed48df43682'
print(digest)
s=source.decode()
def decode(name):
    return ast.literal_eval('['+s.split('static '+name+':')[1].split('=')[1].split('[',1)[1].split('];')[0].replace('&','')+']')
rows,masks,steps=map(decode,['ROWS','MASKS','STEPS'])
print(len(rows),len(masks),len(steps))
look=[]
for r in steps:
    pay(len(r)+128)
    action={}
    classes=defaultdict(int)
    indices=[]
    for end,code,idx,mark in r:
        assert end>=len(indices)
        assert action.setdefault(idx,(code,mark))==(code,mark)
        for c in range(len(indices),end+1):
            classes[idx]|=1<<c
            indices.append(idx)
    assert len(indices)==128
    pay(len(classes))
    for idx,m in classes.items():assert masks[idx]==m
    look.append([(i,action[i]) for i in indices])
print('all classes exact',200000-left)
for state in (9,10):
    pairs=[look[rows[state]][x] for x in b' \nx']
    print(state,pairs)
    assert all(a==(11,0) for _,a in pairs)
    assert pairs[0]==pairs[2] and pairs[1]!=pairs[2]

def fits(a,b):
    return (a.count(10)==b.count(10) and all(
        {u,v}=={10,32} or look[rows[10]][u]==look[rows[10]][v]
        for u,v in zip(a,b)))
words=list(map(bytes,it.product(b' \nx',repeat=2)))
edges={}
for a,b in it.product(words,repeat=2):
    pay(1)
    assert fits(a,b)==fits(b,a)
    edges[a,b]=fits(a,b)
hist=[0]*4
for d in (1,2,3):
    for menu in it.product(list(it.combinations(words,2)),repeat=d):
        pay(1)
        f=tuple(edges[a,b] for a,b in menu)
        assert f==tuple(edges[b,a] for a,b in menu)
        hist[sum(f)]+=1
print('symmetric binary products by free count',hist)
a,b,c=b'x\n',b' \n',b'\n '
assert fits(a,b) and fits(b,c) and not fits(a,c)
print('ternary wedge',a,b,c)
terms=['00','10','*1']
def receipt(x):
    pay(1)
    good=[p for p in terms if all(u==v or u=='*' for u,v in zip(p,x))]
    assert len(good)==1
    return good[0]
def schedule(fixed):
    x=fixed.replace('*','0')
    label=receipt(x)
    children=[]
    p=list(fixed)
    for i,v in enumerate(label):
        if p[i]=='*' and v!='*':
            child=p.copy()
            child[i]='1'
            children.append(''.join(child))
            p[i]='0'
    print(x,label,''.join(p))
    for child in reversed(children):schedule(child)
schedule('**')
print('charges',200000-left)

