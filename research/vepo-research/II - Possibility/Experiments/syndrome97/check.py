from upper import *
forms,hard,nodes,P,G,D=json.loads((Path(sys.argv[1])/'proof.json').read_bytes())
forms={int(i):v for i,v in forms.items()}
d,g,r,p,H,E,f=load()
d.node=nodes
d.unique={tuple(v):i for i,v in enumerate(nodes) if i>=2}
func=Functions(d)
prior,req=json.loads((base/'controls95/target.json').read_bytes())
assert prior==H and all(not x&~H for x in forms.values())
tests=0
for e,z in [tuple(t) for t in req if t!=[M,F]]+[(M^b,F) for b in bits(M)]:
    span={0}
    for j in bits(e):
        span|={x^(forms[j]&z) for x in span}
    assert len(span)==1<<e.bit_count()
    tests+=1
x=mask=0
u=G
while u>1:
    i,l,h=nodes[u]
    assert not (l and h) and not mask&bit(i)
    mask|=bit(i)
    if h:x|=bit(i)
    u=h or l
assert mask.bit_count()==27 and not mask&~P and u and not mask&bit(104)
assert all(r[i][3]==P for i,*_ in hard)
print('verified',tests,'fixed',labels(mask),'ones',labels(x))
assert func.count(D,P)==1<<93
assert not (reduce(xor,[forms[t] for t in bits(M)])&F)
print('bound',4981996002116168838264600729642598400+(1<<93))
for offset in range(8):
    for missing in range(8):
        pool={((a|(b<<1)|((a^b)<<2))^offset)&missing for a in range(2) for b in range(2)}
        assert len(pool)==(1<<min(2,missing.bit_count()))
print('tiny parity passed')
