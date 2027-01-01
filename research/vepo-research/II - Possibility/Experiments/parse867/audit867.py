from earlier836 import cases,observe,reader,instance,SourceSpace,Grounded,Budget,Path,sys,json,gc
from attached_inverse import lift,targets
from streams866 import route,models,labels
from source_space import shapes
from rust_observations import parse
from unittest.mock import patch
from functools import cache
from collections import Counter
E=Path(__file__).parent

def read(f):
    return {r['key']:r for r in map(json.loads,(E.parent/f).read_text().splitlines())}

def versions(a,full,store,w):
    class Files:
        def __init__(self):
            self.streams=dict(zip(a.paths,a.streams,strict=True))
            self.sigs={}
        def get(self,p,default):
            if p not in self.streams:return default
            s=self.streams[p]
            w.charge('scan',len(s))
            sig=tuple(t for t,(g,b) in enumerate(s) if b and (not g or full[abs(g)]==(g>0)))
            self.sigs[p]=sig
            if (p,sig) not in store:
                w.charge('materialize',sum(len(s[t][1]) for t in sig))
                store[p,sig]=b''.join(s[t][1] for t in sig)
            return store[p,sig]
    return Files()

def check(binary,p,inv,A,C,H,K,r,D,expected,w):
    a=p.a
    store={}
    states=[]
    unique={}
    @cache
    def options(path,buf):
        return tuple(targets(path,buf))
    counts=Counter()
    prev=None
    for step,(x,layout) in enumerate(models(A,C,H,K,r,w)):
        full=lift(a.atlas,{i:x[i] for i in a.source},a.archive)
        files=versions(a.atlas,full,store,w)
        w.charge('paths',len(layout),2000000)
        w.charge('logical',sum(K[j][2] for row in layout.values() for j in row),300000000)
        with patch('attached_inverse.targets',options):
            image=observe(a.atlas.paths,files,Budget())
        assert image.keys()==layout.keys()
        for path,b in image.items():
            assert files.sigs[path]==tuple(p.chunks[j][1] for j in layout[path])
            unique.setdefault(b,len(unique))
        if step in (0,r['split'],len(r['path'])):
            assert image==observe(a.atlas.paths,a.atlas.materialize(full),Budget())
        if step==r['split']:
            direct,mid=p.audit(inv,x)
            assert direct==image
        if step in (0,len(r['path'])):
            assert image==observe(a.atlas.paths,p.new if step else p.old,Budget())
        active=labels(x,D)
        if prev is not None:
            counts['caller_changes']+=len(prev^active)
        prev=active
        states.append((x,image))
        w.charge('live',128)
    assert (w['paths'],w['logical'],w['materialize'])==(expected['files'],expected['raw'],expected['once'])
    assert sum(bool(b) for b in store.values())==expected['layouts']
    ids={tuple(sorted((p,unique[b]) for p,b in files.items())) for _,files in states}
    buffers=list(unique)
    records={}
    for j in range(0,len(buffers),8):
        batch=buffers[j:j+8]
        assert all(n>=0 for n in shapes(binary,batch,w))
        records.update(zip(batch,parse(binary,batch,w),strict=True))
        w.charge('live',128)
    def lookup(exe,buffers,work):
        assert exe==binary
        return [records[b] for b in buffers]
    with patch('source_laws.parse',lookup):
        for x,image in states:
            result=inv.verify(image,x)
            counts.update(result)
            w.charge('live',128)
    return dict(work=w,checks=counts,images=len(ids),states=len(states),versions=len(buffers),mid=mid,
                modules=options.cache_info()._asdict())

def main(folder):
    prior=read('donors837/data.log')
    forecast=read('streams866/main.log')
    with reader() as binary:
        for (i,pins,sources),(key,A,C,H,K,r) in zip(cases(folder,binary),route(),strict=True):
            gc.collect()
            assert key==119+12*i
            z=prior[key]
            p=SourceSpace(*sources,binary)
            inv=Grounded(p,binary)
            code,V,B,F,D,L,_=instance(p,inv)
            assert z['refs']==pins and z['code']==code and sorted(V)==z['V']
            assert json.loads(json.dumps([B,F,D,L]))==[z[t] for t in ('B','F','D','K')]
            w=Budget()
            result=check(binary,p,inv,A,C,H,K,r,D,forecast[key],w)
            print(json.dumps(dict(result,key=key,mapping=code,grounding=inv.discovery,discovery=p.discovery,
                                  parsing=inv.parsing),sort_keys=True),flush=True)
            del p,inv
if __name__=='__main__':main(Path(sys.argv[1]))
