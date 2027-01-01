"""Disposable Vepo source views and independent checks. Only for a dedicated remote runner."""
import hashlib, itertools, json, os, subprocess, sys, tempfile
from pathlib import Path
from contextlib import contextmanager

BIN=Path(sys.argv[1]).resolve(strict=True)
ROOT=Path(__file__).resolve().parent
def sha(data):
    return hashlib.sha256(data).hexdigest()
def cubes(letters):
    return [''.join(c) for n in range(len(letters)+1) for c in itertools.combinations(letters,n)]
class Lab:
    def __init__(self,home,files):
        self.home=home
        self.repo=home/'source'
        self.repo.mkdir()
        self.env=dict(PATH=os.environ["PATH"],HOME=str(home),TMPDIR=str(home),
                      GIT_CONFIG_NOSYSTEM='1',GIT_AUTHOR_NAME='Lab',GIT_COMMITTER_NAME='Lab',
                      GIT_AUTHOR_EMAIL='lab@example.invalid',GIT_COMMITTER_EMAIL='lab@example.invalid',
                      GIT_AUTHOR_DATE='2026-12-15T00:00:00+0000',GIT_COMMITTER_DATE='2026-12-15T00:00:00+0000',
                      VEPO_DATA_DIR=str(home/'data'),VEPO_NO_SHIM='1',VEPO_EVENTS='off')
        self.call('git','init','-q','-b','main')
        for name,body in files.items(): (self.repo/name).write_text(body)
        self.call('git','add','-f','--',*files)
        self.call('git','commit','-qm','base')
        self.base=self.call('git','rev-parse','HEAD').strip()
        self.ops=[]
        self.v('init')
        self.v('new','seed')
    def call(self,*cmd,stdin=None,cwd=None):
        res=subprocess.run(cmd,cwd=cwd or self.repo,input=stdin,capture_output=True,env=self.env,timeout=30,text=True)
        if res.returncode: raise ValueError((cmd[:5],res.returncode,res.stderr[-500:]))
        return res.stdout
    def v(self,*args,stdin=None):
        out=self.call(BIN,*args,stdin=stdin)
        self.ops.append([list(args),sha(out.encode()) if args[0]=='read' else out.strip()[:512]])
        return out
    def delta(self,name,path,body):
        self.v('new',name)
        self.v('edit',name,path,'--stdin',stdin=body)
    def snapshot(self,ref,files):
        observed={p:self.v('read',ref,p) for p in files}
        assert observed==files,(ref,observed,files)
        return observed
    def evidence(self):
        assert self.call('git','rev-parse','HEAD').strip()==self.base
        assert not self.call('git','diff','HEAD','--')
        return dict(base=self.base,calls=self.ops)

@contextmanager
def lab(files):
    with tempfile.TemporaryDirectory() as d:
        yield Lab(Path(d).resolve(),files)

# Panel requests are concrete (page, panel) tuples. A fetch sends up to width
# panels for the same page. The cap applies per dashboard refresh.
app="""import json, pathlib, runpy
read=lambda name:runpy.run_path(str(pathlib.Path(name+'.py')))['value']
panels=['summary','forecast'] + read('compare') + read('trends')
width=read('batch')
trips=[]
for page in range(read('prefetch')):
    for p in range(0,len(panels),width):
        trips.append([page, panels[p:p+width]])
print(json.dumps(trips))
"""
def dashboard():
    knobs={'A':('compare',[],['compare-1','compare-2']), 'B':('trends',[],['trend-1','trend-2']),
           'C':('prefetch',1,2),'D':('batch',1,2)}
    def files(keys):
        return {'dashboard.py':app,**{f+'.py':'value = '+repr(on if k in keys else off)+'\n' for k,(f,off,on) in knobs.items()}}
    rows={}
    with lab(files('')) as l:
        refs={k:'agent-'+k.lower() for k in knobs}
        for k,(f,_,_) in knobs.items():
            l.delta(refs[k],f+'.py',files(k)[f+'.py'])
        for keys in cubes('ABCD'):
            ref='seed' if not keys else refs[keys] if len(keys)==1 else 'mix-'+keys.lower()
            if len(keys)>1:
                l.v('compose',*(refs[k] for k in keys),'--as',ref,'--fail-on-conflict')
            observed=l.snapshot(ref,files(keys))
            trials=[]
            for _ in range(2):
                with tempfile.TemporaryDirectory(dir=l.home) as d:
                    for name,body in observed.items(): (Path(d)/name).write_text(body)
                    trips=json.loads(l.call(sys.executable,'-B','-I','dashboard.py',cwd=d))
                    expected=['summary','forecast']
                    if 'A' in keys: expected+=['compare-1','compare-2']
                    if 'B' in keys: expected+=['trend-1','trend-2']
                    assert sorted((p,t) for p,ts in trips for t in ts)==sorted(itertools.product(range(1+int('C' in keys)),expected))
                    trials.append(trips)
            assert trials[0]==trials[1]
            rows[keys]=dict(ref=ref,requests=len(trips),trips=trips,files={p:sha(s.encode()) for p,s in observed.items()})
        # Independent expectations from a panel-count model.
        for k,r in rows.items():
            assert r['requests']==(2+2*('A' in k)+2*('B' in k))*(1+('C' in k))//(1+('D' in k))
        assert [k for k,r in rows.items() if r['requests']>8]==['ABC']
        assert rows['ABCD']['requests']==6
        return dict(rows=rows,limit=8,base_files=files(''),changes=knobs,**l.evidence())

if __name__=='__main__':
    version=subprocess.check_output([BIN,'--version'],text=True).strip()
    assert 'clean)' in version
    meta=dict(vepo=version,sha256=sha(BIN.read_bytes()),python=sys.version)
    result=dashboard()
    (ROOT/'rollback.json').write_text(json.dumps(dict(**result,**meta),indent=2))
    print({k:r['requests'] for k,r in result['rows'].items()})
