from earlier836 import cases,observe,reader,instance,SourceSpace,Grounded,fingerprint,Budget,valid,Path,sys,json,gc
from attached_inverse import lift
from repair_rules import holds,labels
from repair_sources import changed
from cert851 import read,transfer,E

def check(problem,inv,images,z,shared,args):
    code,V,B,F,D,K,_=args
    obs={i:q for i,(p,q,v) in enumerate(K)}
    A,C,L,R=[{i:i in ids for i in V} for ids in z['bits']]
    assert not shared or L==R
    assert labels(L,obs)==labels(R,obs)==set(z['active'])
    a=problem.a
    def project(x,w):
        full=lift(a.atlas,{i:x[i] for i in a.source},a.archive)
        return observe(a.atlas.paths,a.atlas.materialize(full),w)
    records=[]
    finals=[]
    for j,(start,final) in enumerate(((A,L),(C,R))):
        w=Budget()
        assert valid(start,B) and valid(final,F)
        before=project(start,w)
        assert before==images[j]
        after,report=problem.audit(inv,final)
        finals.append(after)
        diff=labels(start,obs)^labels(final,obs)
        paths=changed(before,after)
        assert set(paths)=={K[i][0] for i in diff}
        dist=sum(start[i]!=final[i] for i in V)
        assert dist==z['pair'][j]
        records.append(dict(d=dist,paths=len(paths),edits=len(diff),bill=sum(K[i][2] for i in diff),
                            caller_changes=len(labels(start,D)^labels(final,D)),start=w,audit=report))
    assert finals[0]==finals[1]
    assert z['radius']==max(row['d'] for row in records)
    return dict(radius=z['radius'],gap=z['gap'],novel=finals[0] not in images,checks=records)

def main(folder):
    panel={r['key']:r for r in read('runs850/main.log') if r['tag']=='provider'}
    prior={r['key']:r for r in read('donors837/data.log')}
    add=[json.loads((E/(tag+'.log')).read_text()) for tag in ('low','normal')]
    success=[r['visible'] for r in add if 'unknown' not in r]
    if success:
        panel[143]['visible']=success[0]
        assert all(z['front']==success[0]['front'] for z in success)
    with reader() as binary:
        for i,pins,sources in cases(folder,binary):
            gc.collect()
            k=119+12*i
            r=prior[k]
            p=SourceSpace(*sources,binary)
            inv=Grounded(p,binary)
            args=instance(p,inv)
            code,V,B,F,D,K,_=args
            assert r['refs']==pins and r['code']==code and sorted(V)==r['V']
            assert json.loads(json.dumps([B,F,D,K]))==[r[t] for t in ['B','F','D','K']]
            images=[observe(p.a.atlas.paths,s,Budget()) for s in sources]
            out=dict(key=k,mapping=code,discovery=p.discovery,grounding=inv.discovery,parsing=inv.parsing)
            for label in ('visible','physical'):
                if label not in panel[k]:continue
                out[label]=check(p,inv,images,panel[k][label],label=='physical',args)
            print(json.dumps(out,sort_keys=True),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
