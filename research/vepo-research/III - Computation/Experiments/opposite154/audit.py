import json,sys,zlib
from pathlib import Path
from collections import Counter
from hashlib import sha256
from client import path
def wire(o):return (json.dumps(o,sort_keys=True,separators=(',',':'))+'\n').encode()
def compile_view(meta,z,t):
    s=z['statuses']
    h=len(meta['layers'])
    planes=[0,0]
    errors={}
    for i,pair in enumerate(reversed(meta['layers'])):
        for j,k in enumerate(pair):
            if s.get(k):
                planes[j]|=1<<i
                errors[str(2*i+j)]=s[k]
    return dict(layout=sha256(wire(meta)).hexdigest(),ordinal=t,tape=sha256(wire(z['tape'])).hexdigest(),planes=planes,rows=[s[b] for b in meta['bases']],tree=s.get(meta['tree']),blob=s.get(meta['blob']),errors=errors,payload=z['payload'])
def emit(meta,v,i,order):
    files=[]
    p=meta['pins'][i]
    for x in order:
        a,b=v['planes']
        k=((a&~x)|(b&x)).bit_length()-1
        failure=v['rows'][i] or v['tree'] or (v['errors'][str(2*k+(x>>k&1))] if k>=0 else None) or v['blob']
        y=failure or v['payload'][meta['cas'][i] if x==meta['edits'][i] else meta['dig']]
        if type(y)==str:return dict(delta_id=p,draft=None,status='unavailable',error=y)
        files.append(dict(y,path=path(x,len(meta['layers']))))
    return dict(delta_id=p,draft=None,status='parse_error' if any(f['issue'] for f in files) else 'clean',files=files)
def audit(p):
    obj=json.loads(Path(p).read_bytes())
    m=obj['meta']
    X=range(1<<len(m['layers']))
    orders=[[x] for x in X]+[X,list(reversed(X))]
    totals=Counter()
    hist=Counter()
    schedule=[]
    packets=[]
    print('meta',len(wire(m)))
    for t,c in enumerate(obj['trace']):
        z,=c['result']['opposite']['chunks']
        a=wire(compile_view(m,z,t))
        packets.append(a)
        v=json.loads(a)
        expect=[o['report'] for o in c['observed']]
        actual=[dict(tool='tree-sitter',results=[emit(m,v,i,o) for i in range(len(v['rows']))]) for o in orders]
        assert actual==expect
        totals.update(namespace=sum('cannot read Git tree' in (x or '') for x in v['rows']),full=len(wire(actual)),compact=len(a),evidence=len(wire(z['tape'])),fullZ=len(zlib.compress(wire(actual),9)),compactZ=len(zlib.compress(a,9)))
        inactive=0
        labels=set()
        for i,k in enumerate(m['bases']):
            gate={k,m['tree']}|{pair[(m['edits'][i]>>(4-j))&1] for j,pair in enumerate(m['layers'])}
            if gate.intersection(c['loss']):
                inactive+=1
                continue
            for report in expect[:-2]:
                row=report['results'][i]
                labels.add(row['error'] if 'error' in row else row['files'][0]['digest'])
        cert=max(len(m['pins']),inactive+len(labels))
        assert z['positions']==cert,(t,cert,z['positions'])
        j=c['result']['joint']['chunks'][0]['positions']
        totals.update(lower=cert,better=int(j>cert),scope=int(m['blob'] in c['loss']),saving=j-cert,saveOriginal=(j-cert)*int(m['blob'] in c['loss']))
        hist[z['positions']]+=1
        if t in (0,13,28,29,30):print(t,z['positions'],v['rows'][0],actual[31]['results'][0].get('error'))
        schedule.append([(e['row'],e['x']) for e in z['tape']])
    print(totals,hist)
    Path(p).with_name('receipt'+Path(p).stem[-1]+'.jsonl').write_bytes(b''.join(packets))
    return schedule
assert audit(sys.argv[1])==audit(sys.argv[2])
print('schedule identity')

