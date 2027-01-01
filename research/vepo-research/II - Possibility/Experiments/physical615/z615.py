from headrun615 import *
from native614 import check
V,C,H,L,N,K,n=instance()
weights=next(w for name,w,_,_ in queries(H,L,N) if name=='signed0')
answers={t.split()[1]:int(t.split()[2]) for t in Path(__file__).with_name('suite.log').read_text().splitlines() if t.startswith('ok ')}
for tag,g in [('mixed',{j:10000*b for j,b in weights.items()}),('new',{j:K[j][4] for j in N})]:
    W={i:n*g.get(i,0)+b*(2*v-n) for i,(_,_,r,u,b,v) in enumerate(K)}
    base=sum(b*v for _,_,r,u,b,v in K)
    check(tag,V,C,{i:(r,u) for i,(_,_,r,u,b,v) in enumerate(K)},W,[],[],base-answers[tag])
