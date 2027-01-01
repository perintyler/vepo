import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'reader62'))
from reader import Witness,combine,server
import sys
from pathlib import Path
from dataclasses import replace
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bind61'))
from adapter import hasher

from fixture import restore
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'names86'))
from online import Online
from pathlib import Path
import contextlib,subprocess,sys,json,os,hashlib
root,exe,lib,output,probe=map(lambda x:Path(x).resolve(),sys.argv[1:])
root.mkdir(mode=0o700)
env={k:v for k,v in os.environ.items() if not k.startswith(('VEPO_','GIT_'))}
env.update(HOME=str(root),GIT_CONFIG_NOSYSTEM='1')
calls=requests=occurrences=0
recipe=('b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6','syntax.go.v1')
print('tools',recipe,flush=True)
assert hashlib.sha256(exe.read_bytes()).hexdigest()==recipe[0]
assert hashlib.sha256(lib.read_bytes()).hexdigest()=='2188e1f07b7823cd7bffa16c3392cc2d87894f8cfe190f28c19871c95e7a47ec'
digest=hasher(lib)
def args(*a):
    global calls
    assert calls<200
    calls+=1
    return [exe,'-C',root,*a]
def call(*a,data=None,check=True):
    r=subprocess.run(args(*a),input=data,text=True,capture_output=True,timeout=20,cwd=root,env=env)
    if check and r.returncode:raise RuntimeError((a,r.returncode,r.stderr))
    return r
def read(pin,path):
    return call('read',pin,path,'--json',check=False)
def latest(ref):
    return json.loads(call('op','log','--ref',ref,'-l','1','--json').stdout)[0]
@contextlib.contextmanager
def stream():
    with subprocess.Popen(args('syntax','--stream'),cwd=root,env=env,text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as process:
        def ask(ids,paths):
            global requests,occurrences
            requests+=1
            occurrences+=len(paths)*len(ids)
            assert occurrences<=44000
            wire=json.dumps(dict(paths=paths,deltas=ids),separators=(',',':'))+'\n'
            process.stdin.write(wire)
            process.stdin.flush()
            line=process.stdout.readline()
            row=json.loads(line)
            row.update(tx=len(wire.encode()),rx=len(line.encode()))
            assert [r['delta_id'] for r in row['report']['results']]==ids,row
            return row
        try:yield ask
        finally:
            process.stdin.close()
            assert process.wait(timeout=10)==0
subprocess.run(['git','init','-q','-b','main'],env=env,cwd=root,check=True)
base=restore(root)
assert base=='9b3d5493b7862cc53c4bd4f6e7ea62e73d35703f'
call('init')
import zlib
from collections import Counter
from client import gather

objects={}
def loose(kind,data):
    body=kind+b' '+str(len(data)).encode()+b'\0'+data
    oid=hashlib.sha1(body).hexdigest()
    p=root/'.git'/'objects'/oid[:2]/oid[2:]
    p.parent.mkdir(exist_ok=True)
    with p.open('xb') as f:f.write(zlib.compress(body))
    objects[oid]=p
    return oid

from client import path
from itertools import product
import random
h=2
source=b'package p\nvar v8 int\n'
blob=loose(b'blob',source)
dig=digest(source)
def children(pair):
    return b''.join(b'40000 '+c+b'\0'+bytes.fromhex(k) for c,k in zip([bytes([97+j]) for j in range(len(pair))],pair))
layers=[]
body=b'100644 leaf.go\0'+bytes.fromhex(blob)
for j in reversed(range(h)):
    pair=[]
    for b in range([13,3][j]):
        tag=loose(b'blob',f'tag{j}-{b}'.encode())
        pair.append(loose(b'tree',body+b'100644 z\0'+bytes.fromhex(tag)))
    layers.insert(0,pair)
    body=children(pair)
tree=loose(b'tree',body)
who=b'Fixture <fixture@example.invalid> 946684800 +0000'
edits=[[0]+[3*b for b in range(1+3*i,4+3*i)] for i in range(4)]
idx=list(range(len(edits)))
words=list(range(39))
paths=[path(x,h) for x in words]
pins=[];bases=[];cas=[]
sources=[]
for i,x in enumerate(edits):
    b=loose(b'commit',b'tree '+tree.encode()+b'\nauthor '+who+b'\ncommitter '+who+b'\n\ndiamond '+str(i).encode()+b'\n')
    bases.append(b)
    ref='variant'+str(i)
    call('new',ref,'--base',b)
    parent=latest(ref)['new_delta_id']
    entries=[]
    tags={}
    for word in x:
        c=len(sources)+8
        text=f'package p\nvar q{c} int\nvar marker int\n'
        if c==22:text='package p\nvar qq = )\n'
        if c==23:text='package p\nvar distinct bool\n'
        sources.append(text)
        tags[str(word)]=digest(text.encode())
        entries.append(dict(path=paths[word],expected_digest=dig,content=text))
    cas.append(tags)
    call('edit',ref,'--expected-delta-id',parent,'--batch','-',data=json.dumps(entries))
    op=latest(ref)
    assert op['old_delta_id']==parent
    pin=op['new_delta_id']
    pins.append(pin)
    print('row',i,b,parent,pin,cas[-1],flush=True)
    for entry in entries:
        name=entry['path']
        assert json.loads(read(pin,name).stdout)==dict(delta_id=pin,path=name,content=entry['content'],executable=False)
    p=paths[next(w for w in words if w not in x)]
    assert json.loads(read(pin,p).stdout)==dict(delta_id=pin,path=p,content=source.decode(),executable=False)
loose_cas={p.parent.name+p.name:p for p in (root/'.vepo'/'objects').glob('*/*') if p.is_file()}
allcas=[k for row in cas for k in row.values()]
assert len(set(allcas))==len(sources) and set(loose_cas)=={allcas[14]},(loose_cas,cas)
objects.update(loose_cas)
meta=dict(pins=pins,edits=edits,bases=bases,tree=tree,layers=layers,blob=blob,dig=dig,cas=cas)
trusted={k:p.read_bytes() for k,p in objects.items()}
print('unique objects',len(objects))
held={}
def adjust(absent,cost):
    for k,p in objects.items():
        if k in absent and k not in held:
            target=root/('hold-'+k)
            assert not target.exists()
            p.rename(target)
            held[k]=target
            cost['withdraw']+=1
        if k not in absent and k in held:
            hold=held[k]
            assert not p.exists()
            hold.rename(p)
            del held[k]
            cost['restore']+=1

orders=[[b] for b in words]+[words,words[::-1]]
cases=[set(),set(),{allcas[14]},{blob},{tree},{bases[2],layers[0][4]},{layers[1][1]},{*loose_cas,bases[0]},set(),set(),{blob,*bases[1:]},{layers[0][2],blob},set()]
rng=random.Random(162)
ledger=[]
witnesses={(pins[i],paths[w]):Witness(pins[i],paths[w],False,cas[i][str(w)]) for i in idx for w in edits[i]}
tools=(recipe[0],'2ad7a0981068186478d4bed57f5b6b39dc0f7929fd8a61d3383a0618ce1e3421')
print('recipe',tools,flush=True)
def project(i,x,name):
    pin=pins[i]
    d=cas[i][str(x)]
    event=dict(pin=[pin,name,d],tool=tools)
    if t==8 and i==0 and x==edits[0][-1]:
        event.update(reject='recipe',requested=['changed',tools[1]])
        return None,event
    event['index']=len(ledger)
    r=reader(pin,name)
    assert len(ledger)==event['index']+1
    if r.returncode:
        event.update(reject='read')
        return None,event
    item=json.loads(r.stdout)
    assert item['delta_id']==pin and item['path']==name and item['executable'] is False
    data=item['content'].encode()
    assert digest(data)==d
    ok,issue=engine.project(data,event)
    if not ok:return None,event
    assert issue is None
    f=dict(path=name,language='Go',digest=d,executable=False,issue=None)
    o=dict(status='clean',delta_id=pin,draft=None,files=[f])
    return dict(report=dict(tool='tree-sitter',results=[o]),origin='guarded'),event

cost=Counter()
import sqlite3
with contextlib.closing(sqlite3.connect((root/'.vepo'/'vepo.db').as_uri()+'?mode=ro',uri=True)) as db:
    saved=[db.execute('select id,base_json,ops_json,conflicts_json from deltas where id=?',(pin,)).fetchone() for pin in pins]
print('registration',sum(len(k.encode()) for r in saved for k in r))
def admit(i,row):
    pin,base,ops,conflicts=row
    if pin!=pins[i] or json.loads(base)!=dict(git_oid=bases[i],repo_root=str(root)) or json.loads(conflicts):return {}
    vec=json.loads(ops)
    if len(vec)!=len(edits[i]) or {v['path'] for v in vec}!={paths[w] for w in edits[i]}:return {}
    accepted={}
    for v in vec:
        name=v['path']
        w=paths.index(name)
        op=v['op']
        if v['tier']!='Anchored' or op['kind']!='replace_anchor':continue
        if set(op)!={'kind','anchor_before','target','anchor_after','replacement'}:continue
        left,target,right=[op[k].encode() for k in ('anchor_before','target','anchor_after')]
        if left+target+right!=source or not target:continue
        data=left+op['replacement'].encode()+right
        if digest(data)!=cas[i][str(w)]:continue
        accepted[w]=data
    return accepted
accepted=[admit(i,row) for i,row in enumerate(saved)]
assert [len(a) for a in accepted]==[4,4,4,3]
def mutate(field,data):
    r=list(saved[0])
    ops=json.loads(r[2])
    ops[0]['op'][field]=data
    r[2]=json.dumps(ops)
    return r
for mod in (mutate('replacement','xx'),mutate('anchor_before','wrong'),mutate('kind','put_blob'),saved[1]):
    assert 0 not in admit(0,mod)
def derive(i,x,name):
    pin=pins[i]
    d=cas[i][str(x)]
    event=dict(pin=[pin,name,d],tool=tools)
    if t==8 and i==0 and x==edits[0][-1]:
        event.update(reject='recipe',requested=['changed',tools[1]])
        return None,event
    if x not in accepted[i]:
        event['reject']='storage'
        return None,event
    data=accepted[i][x]
    ok,issue=monitors[m].project(data,event)
    if not ok:return None,event
    assert issue is None
    f=dict(path=name,language='Go',digest=d,executable=False,issue=None)
    o=dict(status='clean',delta_id=pin,draft=None,files=[f])
    return dict(report=dict(tool='tree-sitter',results=[o]),origin='anchored'),event
stats={m:Counter() for m in ['native','joint','queue','fused','derived','allrows']}
trace=[]
try:
    with contextlib.ExitStack() as st:
        clients={m:st.enter_context(stream()) for m in stats}
        reader=st.enter_context(server(args('mcp'),root,env,witnesses,digest,ledger))
        engine=Online(reader,digest,pins,exe,probe,tools)
        monitors={m:Online(None,digest,pins,exe,probe,tools) for m in ('derived','allrows')}
        for t,loss in enumerate(cases):
            adjust(loss,cost)
            print('case',t,sorted(loss),flush=True)
            result={}
            order=rng.sample(idx,len(idx))
            for m in ('joint','queue','fused','derived','allrows'):
                views={}
                chunks=[]
                for group in [order]:
                    fn,z=gather(**meta,ask=clients[m],group=group,mode='joint' if m=='joint' else 'queue',bridge=project if m=='fused' else derive if m in monitors else None,allrows=m=='allrows')
                    views.update({i:fn for i in group})
                    chunks.append(z)
                    for f in ('positions','calls','tx','rx','parses','plan','symbolic'):stats[m][f]+=z.get(f,0)
                result[m]=dict(chunks=chunks,reports=[dict(tool='tree-sitter',results=[views[i](i,o) for i in idx]) for o in orders])
            def seq(m):return [(e['row'],e['x']) for e in result[m]['chunks'][0]['tape']]
            assert seq('queue')==seq('fused')==seq('derived')
            print('cumulative',t,stats['fused'],engine.cost,len(ledger)-1,flush=True)
            observed=[clients['native'](pins,[paths[x] for x in o]) for o in orders]
            cold=t%len(orders)
            with stream() as ask:fresh=ask(pins,[paths[x] for x in orders[cold]])
            assert fresh['report']==observed[cold]['report']
            cost.update(cold=fresh['parses'],orderedparses=sum(e['parses'] for e in observed[-2:]))
            for m,z in result.items():assert z['reports']==[e['report'] for e in observed],(t,m)
            for e in observed[:-2]:
                stats['native'].update(calls=1,positions=len(idx),tx=e['tx'],rx=e['rx'],parses=e['parses'])
            trace.append(dict(loss=sorted(loss),result=result,observed=observed,fresh=fresh))
finally:adjust(set(),cost)
assert all(p.read_bytes()==trusted[k] for k,p in objects.items())
assert trace[0]['result']['joint']['chunks'][0]['positions']==len(allcas)+2
print('reads',len(ledger)-1,'wire',sum(a['tx'] for a in ledger),sum(a['rx'] for a in ledger),'engine',engine.cost)
print('monitors',{m:e.cost for m,e in monitors.items()})
assert engine.cost['probes']+sum(e.cost['probes'] for e in monitors.values())<=50
print(stats,cost,calls,requests,occurrences)
output.write_text(json.dumps(dict(trace=trace,meta=meta,ledger=ledger,engine=engine.cost,saved=saved,monitors={m:e.cost for m,e in monitors.items()}),separators=(',',':'),sort_keys=True)+'\n')
