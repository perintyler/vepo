from earlier836 import fetch,error,instance,SourceSpace,Grounded,reader,observe,Budget,Path,json,gc,sys,hashlib
from source_route import run,donor
E=Path(__file__).parent

def checked(path,digest):
    buf=(E.parent/path).read_bytes()
    assert hashlib.sha256(buf).hexdigest()==digest
    return buf.decode()

def trial(binary,sources,r):
    r['stage']='discover'
    p=SourceSpace(*sources,binary)
    r['discovery']=p.discovery
    r['stage']='ground'
    inv=Grounded(p,binary)
    r.update(grounding=inv.discovery,parsing=inv.parsing)
    code,V,B,F,D,K,_=instance(p,inv)
    r['stage']='donors'
    w=r['donor']=Budget()
    inputs=[]
    for src in sources:
        x=donor(p,observe(p.a.atlas.paths,src,w),w)
        inputs.append(sorted(i for i in x if x[i]))
    r.update(V=sorted(V),B=B,F=F,D=D,K=K,code=code,inputs=inputs)
    r['stage']='run'
    result=run(p,inv)
    assert result['mapping']==code
    if r['tag']=='control':
        assert dict(result,revisions=r['refs'])==json.loads((E.parent/'native869/native.log').read_text())
    r.update(stage='complete',result=result)

def main(folder):
    ix=json.loads(checked('earlier836/sources.json','cc936a6f5aaac067b1d8fddbdfb722d389d0afc0796aee9cf2c01869256af800'))
    history=checked('history118/history.txt','b1b5ec9ce6ba97dcadc38078982e51de074fddfae0ca92ca3edfb1d285d78ca1').splitlines()
    spans=[('control',215,199)]+[('gap',i,i-8) for i in range(127,224,24)]+[('wide',i,i-40) for i in range(143,240,48)]
    with reader() as binary:
        for tag,i,j in spans:
            gc.collect()
            Budget().charge('live',1)
            refs=[history[i],history[j]]
            sources=[fetch(folder,p,ix) for p in refs]
            r=dict(tag=tag,key=i,end=j,refs=refs)
            try:trial(binary,sources,r)
            except (ValueError,OverflowError,RuntimeError) as exc:r['error']=error(exc)
            print(json.dumps(r,sort_keys=True),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
