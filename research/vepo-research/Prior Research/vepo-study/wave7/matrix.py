"""Rebuild all observed test-code pairs with no source edits in the checkout."""
from pathlib import Path
import hashlib,json,subprocess as sp,sys,tempfile,itertools,concurrent.futures as cf
base=Path(__file__).resolve().parent
root=base.parent
w=root/'wave5'
def load(p):return json.loads(p.read_bytes())
def write(p,obj):p.write_text(json.dumps(obj,indent=1))
def digest(raw):return hashlib.sha256(raw).hexdigest()
modules=dict(P='proc_sampler',Q='queue_report',R='replay_trace',B='bench_guard')
def inventory(c):
    source={}
    meta={}
    for stage in (root/'wave4',w):
        receipts=load(stage/'receipts.json')
        for k,(team,scope) in load(stage/'assignment.json').items():
            if c not in scope:continue
            for role,name in [('code',modules[c]),('tests','test_evidence_'+c)]:
                p=name+'.py'
                f=stage/'code'/k/p
                if not f.is_file():continue
                raw=f.read_bytes()
                rec=receipts[k]
                sha=digest(raw)
                assert rec['files'][p]['sha']==sha and rec['files'][p]['mode']==(c=='R'and role=='code')
                vertex=role+'/'+sha
                source[vertex]=raw
                meta.setdefault(vertex,[]).append([k,team,rec['pin']])
    return source,meta
def common(c):
    d={f.name:f.read_bytes()for f in (w/'base').glob('*.py') if not f.name.startswith('test_')}
    d.update({f.name:f.read_bytes()for f in (w/'final').glob('*.py')if not f.name.startswith('test_')})
    d['suite.py']=(w/'suite.py').read_bytes()
    d['held_'+c+'.py']=(w/'held'/('held_'+c+'.py')).read_bytes()
    return d
runner="""import sys,json,resource
sys.path.insert(0,'.')
from suite import run
d=run([sys.argv[1]])
d.pop('details')
u=resource.getrusage(resource.RUSAGE_SELF)
print(json.dumps([d,u.ru_utime+u.ru_stime,u.ru_maxrss]))"""
def run(c,source,vertices):
    items=common(c)
    target='held_'+c
    for v in vertices:
        if v.startswith('code/'):items[modules[c]+'.py']=source[v]
        else:
            target='test_evidence_'+c
            items[target+'.py']=source[v]
    with tempfile.TemporaryDirectory()as tmp:
        for name,raw in items.items():(Path(tmp)/name).write_bytes(raw)
        p=sp.run([sys.executable,'-I','-B','-c',runner,target],cwd=tmp,capture_output=True,timeout=45,check=True)
        data,cpu,rss=json.loads(p.stdout)
    status='hit' if data['errors']or data['failed'] else 'miss' if data['n'] and not data['skipped']else 'unknown'
    return dict(vs=vertices,status=status,data=data,cpu=cpu,rss=rss)
def matrix(c):
    source,meta=inventory(c)
    codes=sorted(v for v in source if v.startswith('code/'))
    tests=sorted(set(source)-set(codes))
    with cf.ThreadPoolExecutor(3)as pool:
        obs=list(pool.map(lambda pair:run(c,source,list(pair)),itertools.product(codes,tests)))
    return dict(meta=meta,common={k:digest(x)for k,x in common(c).items()},pairs=obs,control=run(c,source,[]))
if __name__=='__main__':
    for c in modules:
        m=matrix(c);write(base/(c+'.json'),m)
        edges=[r['vs']for r in m['pairs']if r['status']=='hit']
        print(c,len(m['pairs']),len(edges),len(set(itertools.chain(*edges))),m['control']['status'],flush=True)
