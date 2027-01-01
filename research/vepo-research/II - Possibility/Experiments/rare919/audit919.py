from buffer881 import gc,json,Path,Budget,sys,sources,reader,SourceSpace,Grounded,instance
from rare919 import prior
from source_route import prepare
from source_optimum import assemble
from attached_ordinal import fingerprint
from rust_observations import parse
from bisect import bisect_right
from logic913 import graph,Paths,Counter
from verify900 import decode
E=Path(__file__).parent

def case(p,inv,s):
    route,K,images,D,out=prepare(p,inv,'saturate')
    z=prior('buffer881/data.log')
    assert out['mapping']==z['code'] and json.loads(json.dumps(K))==z['K']
    mid={i:i in s['selected'] for i in z['V']}
    from route_audit import audit
    report=audit(p,inv,images,route,mid,s['steps'],s['split'],D)
    w=Budget()
    files=assemble(p,s['active'],w)
    assert fingerprint(files)==report['middle']['image']
    decoded,reading=decode(p,files)
    assert sorted(decoded)==s['active']
    paths=sorted(files)
    records=parse(inv.binary,[files[path] for path in paths],w)
    bychunk=[[] for _ in K]
    prefixes={}
    for name,b in zip(paths,records,strict=True):
        ids=[i for i in s['active'] if K[i][0]==name]
        offsets=[0]
        for i in ids:
            offsets.append(offsets[-1]+K[i][2])
        assert offsets[-1]==len(files[name])
        for kind,lo,hi,k,names in b:
            pos=bisect_right(offsets,lo)-1
            assert 0<=pos<len(ids) and hi<=offsets[pos+1]
            i=ids[pos]
            bychunk[i].append((kind,lo-offsets[pos],hi-offsets[pos],k,names))
            if kind in ('A','D') and names[0] in ('Base','Leaf','cmd_mount'):
                prefixes[i,names[0]]=files[name][:lo].decode().splitlines()[-9:]
    for i in s['active']:assert Counter(bychunk[i])==Counter(inv.observations[i])
    dec,edges,req=graph([p for p,q,n in K],bychunk,inv.files)
    back=Paths(dec,edges,w)
    def freeze(x):return tuple(map(freeze,x)) if isinstance(x,list) else x
    evidence=[]
    for z in prior('unique914/main.log')['found']:
        key=freeze(z['request'])
        assert key in req
        pair=freeze(z['pair'])
        got=back.origins(*key[1:],set(s['active']))
        assert set(pair)<=got.keys()
        evidence.append(dict(key=key,origins=sorted(got.items()),prefix=[prefixes[i,name] for i,p,name,sig in pair]))
    w.charge('live',128)
    return dict(audit=report,work=w,reading=reading,evidence=evidence)
def main(folders):
    s=json.loads((E/'main.log').read_text().splitlines()[-1])
    assert s['mask']==63
    with reader() as binary:
        for key,end,ids,src in sources(folders):
            if key!=16:continue
            assert ids==prior('buffer881/data.log')['refs']
            p=SourceSpace(*src,binary)
            print(json.dumps(case(p,Grounded(p,binary),s),sort_keys=True))
            return
    raise ValueError('source')
if __name__=='__main__':main(list(map(Path,sys.argv[1:])))
