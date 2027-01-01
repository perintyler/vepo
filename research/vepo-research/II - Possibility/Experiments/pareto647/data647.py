from event642 import *
from hashlib import sha256
import json
def data():
    path=Path(__file__).parent.parent/'paths646/fix.log'
    assert sha256(path.read_bytes()).hexdigest()=='e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136'
    rows=dict((tuple(pair),K) for pair,K in [json.loads(s[7:]) for s in path.read_text().splitlines() if s.startswith('chunks ')])
    for p,V,F,G,D in each():yield p,V,F,G,D,rows[p[:2]]
if __name__=='__main__':
    for p,V,F,G,D,K in data():
        if p[2]==0:continue
        H={abs(t) for c in G for t in c}
        if p[0]==16:
            c=G[0]
            a,b=c
            H.add(b+2)
            print('incident',p,[r for r in F if a*-1 in r])
            H.update(abs(t) for r in F if -a in r for t in r)
        print('group',p,G)
        for j,(path,ix,r,g,n,_) in enumerate(K):
            if scope((r,g))&H:print(j,path.split('/')[-1],r,g,n)
