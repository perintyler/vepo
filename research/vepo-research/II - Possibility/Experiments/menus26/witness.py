from distinct import *
from menus import count_snapshots
from hashlib import sha256

def verify_graphs():
    idx=json.loads((base/'obligations11'/'sources.json').read_bytes())
    old,new=(fetch(idx,sys.argv[2],pins[i]) for i in (0,2))
    f=compile_family(old,new)
    for m in menus('02hunk'):
        assert count_snapshots(f,m)==1<<m.optional.bit_count()
        print('distinct certified',m.optional.bit_count())
def verify_receipts():
    folder=base/'relative17'
    old,new,scopes,g,r,table,expand=instance(sys.argv[1])
    m=Menu(**json.loads(Path('conservative.json').read_text())[-1][1])
    files={(p,v):(q,h) for p,v,q,h in json.loads((folder/'files.json').read_text())}
    labels=json.loads((folder/'answers.json').read_text())
    expected='da08006f934a3142fb8e39acf010a07976e8f49ea3644d661212d9481cd6bcde'
    receipts={}
    for line in (folder/'receipts.jsonl').read_text().splitlines():
        mode,request,reply=json.loads(line)
        if mode!='eager': continue
        result,=json.loads(reply)['report']['results']
        assert result['delta_id']==expected and request['deltas']==[expected]
        for path,receipt in zip(request['paths'],result['files'],strict=True):
            assert path==receipt['path'] and path not in receipts
            assert receipt['language']=='Rust' and not receipt['executable']
            receipts[path]=receipt
    assert len(receipts)==len(files)==186
    for p,x,v in labels['labels']:
        q,h=files[p,x]
        assert h==sha256(table[p,x]).hexdigest()
        assert v==(receipts[q]['issue'] is None)
    family=compile_family(old,new)
    spans=defaultdict(list)
    for path,*bounds in family.locations: spans[path].append(bounds)
    product=1
    cover=[]
    for p,scope in scopes.items():
        a,b=[sum(1<<i for i,j in enumerate(scope) if x>>(j-1)&1) for x in (m.low,m.high)]
        choices=[]
        images=set()
        for k in range(1<<len(scope)):
            if a&~k or k&~b: continue
            q,h=files[p,k]
            if p in labels['eligible']: assert receipts[q]['issue'] is None
            else: assert k==0 and old.get(p,b'')==table[p,k]
            choices.append((k,q,h))
            images.add(table[p,k])
        product*=len(images)
        cover.append(dict(path=p,frozen=p not in labels['eligible'],bits=scope,
                         locations=[(scope[i%len(scope)],*bounds) for i,bounds in enumerate(spans[p])],
                         choices=choices))
    print('covered',len(cover),sum(len(item['choices']) for item in cover),'distinct',product)
    assert product==1<<36
    Path(sys.argv[3]).write_text(json.dumps(dict(menu=asdict(m),optional=m.optional,fixture=expected,coverage=cover),indent=1)+'\n')
if __name__=='__main__':
    verify_graphs()
    verify_receipts()
