from context366 import data,Counter,Work
from anchor358 import eliminate,replay
from source_ordinal import quotient,DIRECTORY
from pathlib import Path
from hashlib import sha256
from collections import defaultdict
import json
ids=[900,952,1020,1616]
def control():
    def read(study,digest):
        raw=(Path(__file__).parent.parent/study/'main.log').read_bytes()
        assert sha256(raw).hexdigest()==digest
        return raw.decode().splitlines()
    prior=read('scope356','57f360ca1ed0b28445333fc7cc5d50321b717c4ee79537ba8323ba5ce1c910c3')
    j=next(i for i,s in enumerate(prior)if s.startswith('case 2183 omit '))
    assert prior[j].startswith('case 2183 omit 9664 2827 0 1 ') and prior[j+1]=='removed [(-2024, 1020)]'
    rows=read('protect374','443e5d85ba6644327458c4b0b7b7e5009e7e47b84e0b60c698f9538c2c69ef77')
    M={int(k):n for k,n in json.loads(next(s[7:]for s in rows if s.startswith('counts '))).items()}
    assert set(M)==set(range(16))and sum(M.values())==sum(json.loads(DIRECTORY.read_bytes()))
    return M
def collisions(M,active):
    mask=sum(1<<ids.index(i)for i in active)
    bins=Counter()
    for k,n in M.items():bins[k&mask]+=n
    return sum(v*v for v in bins.values())
def classify(V,C,old,M,charges):
    w=Work()
    rep,R=quotient(set(old),C,w)
    L=defaultdict(set)
    for i,v in rep.items():L[v].add(V[i-1])
    U,Q,T=eliminate(L,R,1,(1,-1),w)
    assert replay(L,R,1,T,w)==(U,Q)
    charges.update(w)
    if Q or any(len(L[v])==1 for v in U):return 'open',len(U),len(Q)
    assert all(rep[i]==v for i,v in rep.items())
    core={old[x]for x in U}
    assert core<=set(ids)
    N=sum(M.values());s=collisions(M,core)
    return sorted(core),(N*N-s)/(N*N),(s-collisions(M,ids))/(N*N)
def run():
    M=control()
    V,C,rep,R,L=data()
    assert len(C)==2828
    active=[c for c in C if len(c)==2 and rep[-c[0]]==rep[c[1]]in ids]
    controlrow=next(c for c in C if len(c)==2 and rep[-c[0]]!=rep[c[1]])
    w=Counter()
    assert len(active)<=58 and (-2024,1020)in active
    for c in [None,controlrow]+active:
        print('omit',c,*classify(V,[r for r in C if r!=c],rep,M,w),flush=True)
    print("total",w)
if __name__=='__main__':run()
