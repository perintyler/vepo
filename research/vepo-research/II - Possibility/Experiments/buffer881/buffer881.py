from transfer870 import fetch,checked,reader,SourceSpace,Grounded,Budget,Path,sys,gc,json,error,instance,donor,observe
E=Path(__file__).parent

def sources(folders):
    ix=[json.loads(checked(name+'/sources.json',h)) for name,h in [
         ('obligations11','9d71e905f91ad30387f1629f8eda3d9a9ed70ccd9d6ea16d88b97520305ad813'),
         ('search14','302bb32f9b75893e42be76e63964c476d619f24941a218c187cee86360a56cd6')]]
    history=checked('history118/history.txt','b1b5ec9ce6ba97dcadc38078982e51de074fddfae0ca92ca3edfb1d285d78ca1').splitlines()
    offsets=[80,64,48,32,24,16,8,0]
    total=0
    for j,key in enumerate(offsets):
        ref=history[key]
        copies=[fetch(folder,ref,index) for folder,index in zip(folders,ix,strict=True) if ref in index]
        assert copies and all(s==copies[0] for s in copies)
        total+=sum(map(len,copies[0].values()))
        assert total<=96*1024**2
        if j:yield offsets[j-1],key,[history[offsets[j-1]],ref],[prev,copies[0]]
        prev=copies[0]

def discover(src,binary,r):
    r['stage']='source'
    p=SourceSpace(*src,binary)
    r['discovery']=p.discovery
    r['stage']='inventory'
    inv=Grounded(p,binary)
    r.update(grounding=inv.discovery,parsing=inv.parsing)
    code,V,B,F,D,K,_=instance(p,inv)
    r['stage']='donors'
    w=r['donor']=Budget()
    inputs=[]
    for s in src:
        x=donor(p,observe(p.a.atlas.paths,s,w),w)
        inputs.append(sorted(i for i in x if x[i]))
    r.update(V=sorted(V),B=B,F=F,D=D,K=K,code=code,inputs=inputs,stage='ready')

if __name__=='__main__':
    with reader() as binary:
        for key,end,refs,src in sources(list(map(Path,sys.argv[1:]))):
            gc.collect()
            Budget().charge('live',1)
            r=dict(key=key,end=end,refs=refs)
            try:discover(src,binary,r)
            except (ValueError,OverflowError,RuntimeError) as exc:r['error']=error(exc)
            print(json.dumps(r,sort_keys=True),flush=True)
