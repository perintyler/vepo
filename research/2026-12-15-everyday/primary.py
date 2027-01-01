"""Exercise the primary workspace, a separate path from native Slots."""
import json,sys,tempfile,subprocess as sp
from pathlib import Path
from isolation import env

def run(exe,home,mode):
    h=home/'repo';h.mkdir()
    e=env(home)
    def cmd(p,*args,fail=True):
        r=sp.run(args,cwd=p,env=e,capture_output=True,timeout=45)
        if fail and r.returncode:raise RuntimeError(r.stderr.decode()[-350:].replace(str(home),'$HOME'))
        return r
    def git(p,*args):return cmd(p,'git',*args).stdout
    def v(*args):return cmd(h,exe,*args).stdout
    git(h,'init','-qb','main')
    (h/'tracked').write_text('base\n');git(h,'add','tracked');git(h,'commit','-qm','base')
    v('init')
    if mode=='existing':v('new','two')
    a=json.loads(v('switch','--create','one','--json'))
    p=Path(a['path'])
    assert p.is_relative_to(h)
    def snapshot():
        return {'work':(p/'tracked').read_text().strip(),'idx':git(p,'show',':tracked').decode().strip(),
                'scratch':(p/'note').read_text().strip() if (p/'note').exists() else None,
                'status':git(p,'status','--porcelain').decode().splitlines(),
                'cached':git(p,'diff','--name-only','--cached').decode().splitlines()}
    r={'build':exe.parents[1].name,'mode':mode,'initial':snapshot()}
    if mode in ('dirty','staged','existing'):
        (p/'tracked').write_text('first\n')
        if mode=='staged':git(p,'add','tracked')
        (p/'tracked').write_text('edited\n');(p/'note').write_text('one only\n')
    if mode=='add-all':git(p,'add','-A')
    r['before']=snapshot()
    result=cmd(h,exe,'switch',*(['--create'] if mode!='existing' else []),'two','--json',fail=False)
    r['code']=result.returncode
    r['error']=result.stderr.decode().replace(str(home),'$HOME')[-340:]
    r['after']=snapshot()
    def view(ref):
        def file(f):
            q=cmd(h,exe,'read',ref,f,fail=False)
            return q.stdout.decode().strip() if q.returncode==0 else None
        return [file('tracked'),file('note')]
    r['one']=view('one')
    r['two']=view('two')
    r['ref_created']=cmd(h,exe,'read','two','tracked',fail=False).returncode==0
    if result.returncode==0:
        r['captured']=json.loads(result.stdout)['captured_ops'];v('switch','one','--json');r['back']=snapshot();r['two_after']=view('two')
    r['host_clean']=not git(h,'status','--porcelain')
    return r
for binary in sys.argv[1:]:
    exe=Path(binary).resolve()
    for mode in ['clean','dirty','existing','staged','add-all']:
        with tempfile.TemporaryDirectory(dir=exe.parents[2]) as d:
            print(json.dumps(run(exe,Path(d),mode)),flush=True)

