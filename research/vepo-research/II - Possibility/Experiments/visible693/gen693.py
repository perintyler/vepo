from exact692 import *
from contextlib import redirect_stdout
from io import StringIO
def make():
    import interpolate691
    a,H,out=region()
    pins,keep=trim(a,H,Work())
    V=check(a,H,keep,interpolate691.compile_all(a,H,keep))
    W=check(a,H,V,compile_all(a,H,V))
    assert S=={abs(i) for r in W for i in r}
    needed=rules(a,H,pins)
    b=a.B|observation(a)|W
    w=Work()
    for name,g,t in [('direct',b,needed),('middle',b|V,needed),('end',b|V|keep,needed)]:
        bad=lossless(g,set(),t,w)
        print(name,len(bad),bad[:2],dict(w),file=__import__('sys').stderr)
    anchor=json.loads(Path('research/possibility/lift_example.json').read_bytes())
    assert set(anchor['active'])=={i for i,v in a.x.items() if v}
    root=Path(__file__).parent.parent/'support692'
    pairs=[]
    for log,prefix in [('main','pair'),('disjoint','extraPair')]:
        for line in (root/(log+'.log')).read_text().splitlines():
            if not line.startswith(prefix+' '):continue
            _,id,rest=line.split(' ',2)
            pairs.append(json.loads('['+rest.replace('] [','],[')+']')[-2:])
    return dict(mapping=anchor['mapping'],guard=sorted(W),overwrite=sorted(pins),
                records=[[c,sorted(d),sorted(m)] for (c,d),[(m,_)] in sorted(out.items())],
                coordinates=sorted(sizes(a)[0]|{2143,2145,2146,2150,2151}),
                retained=sorted(get().seed|{206,1059,1151,1888}),pairs=pairs)
with redirect_stdout(StringIO()):doc=make()
print(json.dumps(doc,sort_keys=True,separators=(',',':')))
