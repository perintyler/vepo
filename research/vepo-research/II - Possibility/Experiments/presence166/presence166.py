from verify165 import *
from hull165 import support
import fit164
from unittest.mock import patch
def annotated(files,w):
    old,new,target=files
    called=set()
    cli=set()
    def call(p,raw,n):
        if raw==target.get(p):
            called.add(n)
            if p.startswith('crates/vepo-cli/'):cli.add(n)
    info=[]
    def capture(inputs,stats):
        ids,tables=observe(inputs,stats,call)
        for n,bit in sorted(ids.items()):
            assert bit==1<<len(info)
            present=False
            local=True
            for p,opts in tables[bit].items():
                lookup=dict(zip(inputs[p],opts,strict=True))
                lookup[b'']=((),0)
                a,b,z=[lookup[d.get(p,b'')] for d in files]
                present|=bool(z[0])
                local&=z in (a,b)
            info.append([present,present and n in called,present and n in cli,local])
        return ids,tables
    with patch.object(fit164,'observe',capture):out=compile3(files,w)
    return info,out
def earned(c,m):
    return {i for i,(a,b) in enumerate(c) if not a&~m and not b&m}
def run(folders):
    data=points()
    for t,ids,files in triples(folders):
        w=Work()
        info,(G,cubes,concrete,stats,budget,base,gains)=annotated(files,w)
        active=[c for c,d in zip(cubes,info,strict=True) if d[0]]
        print(t,'original hits/present/absence',[(h,count(active,m),h-count(active,m)) for h,v,m in data[t]],flush=True)
        checks=set()
        for col,family in enumerate(['present','called','cli']):
            roots=[c for c,d in zip(cubes,info) if d[col]]
            local=sum(d[col] and not d[-1] for d in info)
            counts,R=normalize(G,roots)
            trial=Work()
            F=frontier(G,roots,gains,base,trial)
            for h,v,m in F:
                assert count(roots,m)==h
                assert base-sum(gains[j.bit_length()-1] for j in bits(m))==v
                checks.add(m)
            zero=earned(roots,0)
            full=earned(roots,(1<<len(G.paths))-1)
            atline=earned(roots,data[t][-1][2])
            top=earned(roots,F[0][2])
            newly=top-atline
            shared=Counter(roots[i] for i in newly)
            print(t,family,len(roots),'local',local,counts,'baseline',[len(x) for x in [zero,full,atline]],'gain/lost/sets/largest',[len(newly),len(atline-top),len(shared),max(shared.values(),default=0)],'supported',len(support(F)),'front',[(h,v) for h,v,m in F],trial['states'],flush=True)
        for m in sorted(checks):
            assert concrete(m)==count(cubes,m)
        print(t,'checked',len(checks),dict(w),flush=True)
        print('graph',t,json.dumps(info,separators=(',',':')))
if __name__=='__main__':run(sys.argv[1:])
