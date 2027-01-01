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
    assert calls<850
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
            assert occurrences<=80000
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
import sqlite3,zlib,gzip
from corrected import Monitor
from itertools import product
import random
def fixtures():
    for w in product(['123','"x"'],['123',')=('],*([['123','10i']]*4)):
        yield ('package p\n'+''.join(f'var A{i} = a[{x}](x)\n' for i,x in enumerate(w))).encode()
panel=list(fixtures())
random.Random(206).shuffle(panel)
from collections import Counter
objects={}
def loose(kind,data):
    body=kind+b' '+str(len(data)).encode()+b'\0'+data
    oid=hashlib.sha1(body).hexdigest()
    p=root/'.git'/'objects'/oid[:2]/oid[2:]
    p.parent.mkdir(exist_ok=True)
    with p.open('xb') as f:f.write(zlib.compress(body))
    objects[oid]=p
    return oid


source=b'package p\nfunc original( {\n'
blob=loose(b'blob',source)
dig=digest(source)
basepath='base.go'
path='edit.go'
body=b'100644 base.go\0'+bytes.fromhex(blob)
small=loose(b'tree',body)
tree=loose(b'tree',body+b'100644 edit.go\0'+bytes.fromhex(blob))
who=b'Fixture <fixture@example.invalid> 946684800 +0000'
pins=[];bases=[];entries=[];parents=[]
def verify(i):
    for name,content in [(basepath,source),(path,entries[i])]:
        assert json.loads(read(pins[i],name).stdout)==dict(delta_id=pins[i],path=name,content=content.decode(),executable=False)
for i,data in enumerate(panel+[b'package p\nvar independent = )\n']):
    addon=i==len(panel)
    b=loose(b'commit',b'tree '+(small if addon else tree).encode()+b'\nauthor '+who+b'\ncommitter '+who+b'\n\nvariant '+str(i).encode()+b'\n')
    bases.append(b)
    ref=f'row{i}'
    call('new',ref,'--base',b)
    parent=latest(ref)['new_delta_id']
    parents.append(parent)
    call('edit',ref,path,'--expected-delta-id',parent,'--expected-digest','<missing>' if addon else dig,'--stdin',data=data.decode())
    op=latest(ref)
    assert op['old_delta_id']==parent
    pins.append(op['new_delta_id'])
    entries.append(data)
    verify(i)
    print(i,b,parent,pins[-1],flush=True)
dgs=list(map(digest,entries))
N=len(pins)
assert len(set(dgs))==len(set(pins))==N==65
# Move a mutable name after binding. Requests retain the original immutable pin.
call('edit','row0',path,'--expected-delta-id',pins[0],'--expected-digest',dgs[0],'--stdin',data='package p\nvar moved int\n')
move=latest('row0')
assert move['old_delta_id']==pins[0] and move['new_delta_id']!=pins[0]
verify(0)
with contextlib.closing(sqlite3.connect((root/'.vepo'/'vepo.db').as_uri()+'?mode=ro',uri=True)) as db:
    saved=[db.execute('select id,base_json,ops_json,conflicts_json from deltas where id=?',(pin,)).fetchone() for pin in pins]
registration=sum(len(k.encode()) for r in saved for k in r)
def admit(i,row):
    pin,base,ops,conflicts=row
    if i>=len(panel) or pin!=pins[i] or json.loads(base)!=dict(git_oid=bases[i],repo_root=str(root)) or json.loads(conflicts):return None
    vec=json.loads(ops)
    if len(vec)!=1:return None
    v=vec[0]
    if v['path']!=path or v['tier']!='Anchored':return None
    op=v['op']
    if op['kind']!='replace_anchor' or set(op)!={'kind','anchor_before','target','anchor_after','replacement'}:return None
    left,target,right=[op[k].encode() for k in ('anchor_before','target','anchor_after')]
    if left+target+right!=source or not target:return None
    data=left+op['replacement'].encode()+right
    if digest(data)!=dgs[i] or data!=panel[i]:return None
    return data
accepted=[admit(i,r) for i,r in enumerate(saved)]
print('setup',calls,registration,'admit',sum(s is not None for s in accepted),saved[0],saved[-1],flush=True)
assert sum(s is not None for s in accepted)>=32
for field in ('target','replacement','kind','anchor_after'):
    r=list(saved[0])
    v=json.loads(r[2])
    v[0]['op'][field]='bad'
    r[2]=json.dumps(v)
    assert admit(0,r) is None
assert admit(0,saved[1]) is None
opaque=dgs[-1]
objects[opaque]=root/'.vepo'/'objects'/opaque[:2]/opaque[2:]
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


orders=[[basepath],[path],[basepath,path],[path,basepath]]
cases=[set(),set(),{opaque},{blob},{tree},{bases[i] for i in range(0,N,3)},{small},{opaque,bases[2],blob},{bases[0]},set(),set()]
cases.insert(0,{bases[i] for i in range(0,64,3)})
widths=dict(single=[1]*64)
modes=['edited','memo','bin','pivot','single']
monitors={m:Monitor('remember',accepted) for m in modes[2:]}
memo={m:{} for m in modes}
perm=[i for i,x in enumerate(accepted) if x]
random.Random(205).shuffle(perm)
reps={}
for i in perm:reps.setdefault(id(monitors['bin'].s[i][2]),i)
marks={'bin':list(reps.values()),'memo':[]}
widths['bin']=[len(reps)]
marks.update({m:perm[:sum(widths[m])] for m in widths if m!='bin'})
marks.update(weak=[],pivot=[])
from cached import Columns
from collections import defaultdict
import corrected as ad
routers={m:random.Random(206) for m in ['weak','pivot']}
column=Columns(ad,{i:d for i,d in enumerate(accepted) if d is not None})
def tape(row):
    out=[]
    for x in row.split('\t')[0].split():
        if x[0].isdigit():
            q,p,t,m,r,z,y,e=map(int,x.split(','))
            out.append((q,p,t,m,r,ad.canon[z] if q<165 else z,y,e))
    return out
plans=[]
def route(m,t,live):
    eng=monitors[m]
    def uncovered(i):return i not in eng.bad and eng.lookup(i,accepted[i]) is None
    G=[i for i in live if uncovered(i)]
    if not G:return
    groups=[G]
    r=0
    while groups:
        chosen=[routers[m].choice(G) for G in groups]
        before=len(eng.log)
        eng.batch([(i,accepted[i]) for i in chosen],t,r)
        result=eng.log[before:]
        new=[]
        for G,i,rec in zip(groups,chosen,result,strict=True):
            assert rec['i']==i
            left=[j for j in G if uncovered(j)]
            assert i not in left
            if not left:continue
            if m=='weak' or not rec['ok']:
                new.append(left)
                continue
            a=column.split(i,tape(rec['row']),[i]+left)
            children=defaultdict(list)
            keys={}
            for key,bits in a.items():
                while bits:
                    b=bits&-bits
                    keys[b.bit_length()-1]=key
                    bits^=b
            for j in left:children[keys[j]].append(j)
            new.extend(children.values())
        plans.append([m,t,r,groups,chosen,new])
        groups=new
        r+=1
class Direct(Monitor):
    def __init__(self,name):
        self.name=name
        self.mode='remember'
        self.docs={i:d for i,d in enumerate(accepted) if d is not None}
        assert len({(len(s),tuple(i for i,x in enumerate(s) if x==10)) for s in self.docs.values()})==1
        self.cost=Counter(reg=sum(map(len,self.docs.values())))
        self.bad=set()
        self.log=[]
        self.proof={}
        self.creation=[]
        self.col=Columns(ad,self.docs) if name!='scalar' else None
        self.mem={}
        self.rng=random.Random(206)
    def lookup(self,i,data):
        assert data==self.docs[i]
        self.cost.update(bound=len(data),lookup=1)
        return self.proof.get(i)
    def scalar(self,i,scans,j):
        for h,old in enumerate(scans):
            q,p,t,m,r,z,y,e=old
            self.cost['ranges']+=1
            v=self.docs[j][p:r+1]
            self.cost['sliced']+=len(v)
            tag=q,p,r,v
            if tag in self.mem:
                ans=self.mem[tag]
            else:
                u,b,a,s,c,d=ad.walk(self.docs[j],q,p,[])
                ans=q,p,u,b,a,ad.canon[s] if q<165 else s,c,d
                if a<=r:self.mem[tag]=ans
            if ans!=old:return h,ans
    def evaluate(self,rec,G,t,active):
        i=rec['i']
        if not rec['ok']:return {j:None for j in G if i!=j}
        scans=tape(rec['row'])
        start=ad.work['all']
        if self.col:
            A=self.col.split(i,scans,list(dict.fromkeys([i]+G)))
            keys={}
            for k,bits in A.items():
                while bits:
                    bit=bits&-bits
                    keys[bit.bit_length()-1]=k
                    bits^=bit
        else:
            for old in scans:
                q,p,_,_,r=old[:5]
                self.mem[q,p,r,self.docs[i][p:r+1]]=old
            keys={j:self.scalar(i,scans,j) for j in G}
        self.cost['routing']+=ad.work['all']-start
        for j in G:
            if keys[j] is None:
                assert j not in self.proof
                self.proof[j]=rec['issue'],i
                self.creation.append([t,j,i,j not in active])
        return {j:keys[j] for j in G if keys[j] is not None}
    def run(self,t,live):
        active=set(live)
        G=[i for i in live if i not in self.proof and i not in self.bad]
        if self.name!='cold':
            for rec in self.log:
                if not G:break
                G=list(self.evaluate(rec,G,t,active))
        if not G:return
        groups=[G]
        r=0
        while groups:
            chosen=[self.rng.choice(g) for g in groups]
            before=len(self.log)
            self.batch([(i,accepted[i]) for i in chosen],t,r)
            new=[]
            for g,rec in zip(groups,self.log[before:],strict=True):
                inactive=[j for j in self.docs if j not in active and j not in self.proof] if self.name in ('eager','scalar') else []
                self.cost['shadow']+=len(inactive)
                keys=self.evaluate(rec,g+inactive,t,active)
                buckets=defaultdict(list)
                for j in g:
                    if j in keys:buckets[keys[j]].append(j)
                new.extend(buckets.values())
            plans.append([self.name,t,r,groups,chosen,new])
            groups=new
            r+=1
direct={m:Direct(m) for m in ['eager','scalar']}
monitors.update(direct)
modes.extend(direct)
for m in direct:
    memo[m]={}
    marks[m]=[]

from proof import Proof
class Leaf(Monitor):
    def __init__(self,name):
        self.name=name
        self.mode='remember'
        self.docs={i:d for i,d in enumerate(accepted) if d is not None}
        self.reader=Proof(self.docs,name!='offset')
        self.bad=set()
        self.log=[]
        self.proof={}
        self.creation=[]
        self.cost=Counter(reg=sum(map(len,self.docs.values())))
    def lookup(self,i,data):
        assert data==self.docs[i]
        self.cost.update(bound=len(data),lookup=1)
        return self.proof.get(i)
    def dist(self,j,k):
        self.cost['distance']+=len(self.docs[j])
        return sum(a!=b for a,b in zip(self.docs[j],self.docs[k],strict=True))
    def run(self,t,live):
        before=ad.work.copy()
        active=set(live)
        while True:
            for j in self.docs:
                if j in self.proof or j in self.bad or (j not in active and self.name=='late'):continue
                v=self.reader.match(j)
                if v is not None:
                    self.proof[j]=v
                    self.creation.append([t,j,v[1],j not in active,len(self.log)])
            left=[j for j in live if j not in self.proof and j not in self.bad]
            if not left:break
            if self.log and self.name=='far':
                i=max(left,key=lambda j:min(self.dist(j,g['i']) for g in self.log))
            else:i=left[0]
            self.batch([(i,accepted[i])],t,len(self.log))
            rec=self.log[-1]
            assert rec['i']==i
            if rec['ok']:self.reader.add(rec)
        assert ad.work==before
leaves={m:Leaf(m) for m in ['offset','shift','far','late']}
monitors.update(leaves)
modes.extend(leaves)
for m in leaves:
    memo[m]={}
    marks[m]=[]

print('marks',marks)
def compose(pin,recs):
    for o in recs:
        assert o['delta_id']==pin
        if o['status']=='unavailable':return o
    files=[o['files'][0] for o in recs]
    return dict(status='parse_error' if any(f['issue'] for f in files) else 'clean',delta_id=pin,draft=None,files=files)
def single(pin,f):
    return dict(status='parse_error' if f['issue'] else 'clean',delta_id=pin,draft=None,files=[f])
def run(m,ask,t):
    I=list(range(N))
    tape=[];events=[]
    def query(group,j):
        if not group:return {}
        a=ask([pins[i] for i in group],orders[j])
        tape.append((group,j,a))
        return dict(zip(group,a['report']['results'],strict=True))
    def ok(o):return o['status']!='unavailable'
    if m=='packed':
        packed=query(I,2)
        failed=[i for i in I if not ok(packed[i])]
        left=query(failed,0)
        right=query(failed,1)
        for i in I:
            if i not in left:
                x,y=packed[i]['files']
                left[i]=single(pins[i],x)
                right[i]=single(pins[i],y)
    elif m=='edited':
        right=query(I,1)
        shared=[i for i in I if accepted[i] and ok(right[i])]
        left=query([i for i in I if i not in shared]+shared[:1],0)
        for i in shared[1:]:
            witness=left[shared[0]]
            assert ok(witness)
            f,=witness['files']
            assert f['digest']==dig
            left[i]=single(pins[i],f)
    else:
        left=query(I,0)
        right={}
        cache=memo[m]
        live=[]
        for i in I:
            if accepted[i] is None or not ok(left[i]):continue
            if t==9 and i==1:
                events.append([i,'recipe'])
                continue
            witness,=left[i]['files']
            assert witness['digest']==dig and witness['executable']==False and witness['path']==basepath
            if i in cache:
                events.append([i,'native-hit'])
                right[i]=cache[i]
            else:live.append(i)
        if m in monitors:
            engine=monitors[m]
            start=0
            if m in direct or m in leaves:engine.run(t,live)
            elif m in routers:route(m,t,live)
            for r,n in enumerate(widths.get(m,[])):
                ids=[(i,accepted[i]) for i in marks[m][start:start+n] if i in live]
                engine.batch(ids,t,r)
                start+=n
            for i in live:
                result=engine.lookup(i,accepted[i])
                if not result:
                    if i in engine.bad:events.append([i,'refuse'])
                    continue
                issue,j=result
                events.append([i,j])
                f=dict(path=path,language='Go',digest=dgs[i],executable=False,issue=issue)
                right[i]=single(pins[i],f)
        native=query([i for i in I if i not in right],1)
        for i,v in native.items():
            if accepted[i] is not None and ok(left[i]) and ok(v) and not (i==1 and t==9):
                f,=v['files']
                assert v['delta_id']==pins[i] and f['digest']==dgs[i] and f['path']==path
                cache[i]=v
                events.append([i,'store'])
        right.update(native)
    reports=[dict(tool='tree-sitter',results=[compose(pins[i],[(left if p==basepath else right)[i] for p in order]) for i in I]) for order in orders]
    return dict(reports=reports,tape=tape,events=events)
cost=Counter()
trace=[]
stats={m:Counter() for m in modes}
try:
    with contextlib.ExitStack() as st:
        clients={m:st.enter_context(stream()) for m in modes}
        control=st.enter_context(stream())
        for t,loss in enumerate(cases):
            adjust(loss,cost)
            result={m:run(m,clients[m],t) for m in modes}
            observes=[None]*4
            for j in range(4):
                k=(j+t)%4
                observes[k]=control(pins,orders[k])
            fresh=[]
            for j in range(4):
                with stream() as cold:a=cold(pins,orders[j])
                assert a['report']==observes[j]['report']
                cost.update(cold=a['parses'])
                fresh.append(a)
            for m,z in result.items():
                for j,r in enumerate(z['reports']):
                    for i,(x,y) in enumerate(zip(r['results'],observes[j]['report']['results'],strict=True)):
                        assert x==y,(m,t,j,i,x,y)
                    assert r==observes[j]['report']
                for group,j,a in z['tape']:
                    assert a['report']['results']==[observes[j]['report']['results'][i] for i in group]
                    stats[m].update(parses=a['parses'],bytes=a['tx']+a['rx'],requests=1,targets=len(group),positions=len(group)*len(orders[j]))
            trace.append(dict(loss=sorted(loss),result=result,observes=observes,fresh=fresh))
            print('case',t,stats,flush=True)
finally:adjust(set(),cost)
for i in range(N):verify(i)
assert all(p.read_bytes()==trusted[k] for k,p in objects.items())
for m,engine in monitors.items():print('guard',m,engine.cost,[r['i'] for r in engine.log])
for m,e in direct.items():print('extra',m,len(e.mem),e.col.cost if e.col else {},len(e.creation))
for m,e in leaves.items():print('leaves',m,e.reader.C,len(e.creation))
print('column',column.cost)
print('total',cost,calls,requests,occurrences)
with gzip.open(output,'wt') as f:
    json.dump(dict(tool=recipe,certs={m:e.creation for m,e in leaves.items()},created={m:e.creation for m,e in direct.items()},plans=plans,widths=widths,perm=perm,marks=marks,base=base,bases=bases,parents=parents,pins=pins,move=move,tree=tree,small=small,blob=blob,opaque=opaque,source=source.decode(),entries=[x.decode() for x in entries],dgs=dgs,saved=saved,history=trace,guards={m:q.log for m,q in monitors.items()}),f,separators=(',',':'))

