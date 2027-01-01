from opt619 import *
from data617 import compare as spans
def verify():
    B=Path(os.environ['BUILD'])
    fixtures=[b'pub struct S {pub x:u8}',b'pub struct S{pub y:u8}',b'use types::S; fn f(){let _=S{x:0};}',b'use types::S; fn f(){let _=S{y:0};}',b'pub struct T{x:u8,z:u8}',b'fn f(t:T){let _=T{x:1,..t};}',b'fn f(){let _=T{x:0};}']
    F,err=syn(B,fixtures)
    assert not err
    files={('a',):'lib',('a','types'):'types'}
    d=[[p] for p in ('types','types','lib','lib','lib','lib','lib')]
    active=[[1,0,1,0,1,1,1],[0,1,0,1,1,1,1]]
    for wide in [False,True]:
        rules,stats=requests(d,F,active,files,wide)
        req={k[0]:v for k,v in rules.items()}
        print('fixture',wide,req,stats)
        assert req==({2:(0,),3:(1,),5:(4,)} if wide else {5:(4,)})
        assert stats['unsupported']==1
        mutant=[0,1,1,0,1,1,0]
        assert any(mutant[j] and not any(mutant[i] for i in p) for j,p in req.items())==wide
    inv,K,active,files,rows=load_fields()
    chunks,parts,_,_,active0,files0=corpus()
    assert chunks==K and active0==active and files==files0
    def model(log,key):
        z=int(next(row.split()[-1] for row in (local/log).read_text().splitlines() if row.startswith('model '+key+' ')),16)
        return labels(K,{i:bool(z>>i&1) for i in inv.problem.a.source})
    buffers=[]
    groups=[]
    for tag,mask in [('original',active[2]),('direct',model('opt.log','False mixed')),('wide',model('split.log','1135 False'))]:
        group=defaultdict(list)
        for j,yes in enumerate(mask):
            if yes:group[K[j][0]].append(j)
        groups.append(group)
        print('selected',tag,len(group),[mask[j] for j in (1135,1139,1242)])
        for p,js in group.items():
            data=b''.join(parts[j] for j in js)
            buffers.append(data)
            if p.endswith(('/compute/mod.rs','/compute/spec.rs','/compute/tests.rs')):
                print(p,[(key.decode(),data.count(key)) for key in (b'use super::*;',b'pub use spec::{ComputePlan',b'pub struct ComputePlan',b'ComputePlan {',b'mod spec;',b'mod tests;') if key in data])
    print('assembled',len(buffers),sum(map(len,buffers)))
    live,err=syn(B,buffers)
    assert not err
    converted=[[(t,l,h,k,tuple(items)) for t,l,h,k,items in row] for row in rows]
    spans(parts,groups,converted+live)
if __name__=='__main__':verify()
