from convex336 import *
def encode(R,V):
    t={x:j for j,row in enumerate(R)for x in row}
    return ''.join(chr(97+t[x])for x in sorted(V))
_,_,_,V,C,L=data()
p,q=plans(V,C,L)
obj={'mapping':'30ec7a90f210978605c2730b1e1b39ca32e985de514de358d12df19e055cad52','adversary':(Path(__file__).parent.parent/'mixed335'/'main.log').read_text().split()[-1]}
for b,name,j in [(0,'off',0),(1,'on',0),(-1,'dual',3)]:
    rules=rules334(C,b)
    G=stars(fixed(p,q,b),V,rules)
    H,rows,bad=tie(G,L,Work())
    M,blocks=partial(H,rows,L,bad,j,Work())
    R=pack(M,blocks,L,Work())
    assert not check(R,V,L,rules)
    print(name,cost(R,L))
    obj[name]=encode(R,V)
s=json.dumps(obj,sort_keys=True,indent=2)+'\n'
print(len(s),sha256(s.encode()).hexdigest())
print(s)
