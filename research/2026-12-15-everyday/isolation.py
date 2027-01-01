"""Test a private checkout with a single parked change, an unrelated fresh task and a resume."""
import os,sys,tempfile,subprocess as sp,json,pathlib,hashlib
from pathlib import Path
def env(d):
    e={k:v for k,v in os.environ.items() if not k.startswith(('GIT_','VEPO_','CARGO_','XDG_'))}
    e.update(HOME=str(d),VEPO_SKELETON_DIR=str(d/'pool'),VEPO_CACHE_DIR=str(d/'cache'),VEPO_INDEX_DIR=str(d/'index'),GIT_CONFIG_NOSYSTEM='1',GIT_TERMINAL_PROMPT='0',LC_ALL='C',GIT_AUTHOR_NAME='Benchmark',GIT_AUTHOR_EMAIL='bench@example.invalid',GIT_COMMITTER_NAME='Benchmark',GIT_COMMITTER_EMAIL='bench@example.invalid')
    return e
def probe(exe,d,kind):
    h=d/'host';h.mkdir();e=env(d)
    def run(p,*args):
        r=sp.run(args,cwd=p,env=e,capture_output=True,timeout=90)
        if r.returncode:raise ValueError(r.stderr.decode()[-450:].replace(str(d),'$HOME'))
        return r.stdout.decode().strip()
    def v(*args):return run(h,exe,*args)
    def git(p,*args):return run(p,'git',*args)
    git(h,'init','-qb','main')
    f='source.txt'
    (h/f).write_text('base\n');(h/'.gitignore').write_text('.vepo/\n*.tmp\n')
    git(h,'add','.');git(h,'commit','-qm','base');v('init')
    def snap(p):
        return dict(slot=p.name,work=(p/f).read_text().strip(),index=git(p,'show',':'+f),new=(p/'notes.md').read_text().strip() if (p/'notes.md').exists() else None,ignored=(p/'only-a.tmp').exists(),porcelain=git(p,'status','--porcelain=v1').splitlines(),staged=git(p,'diff','--cached','--name-only'),ref=git(p,'rev-parse','HEAD')==git(h,'rev-parse','HEAD'))
    a=Path(v('slot','create','a'))
    if kind in ('both','staged','mixed','sync','undo'):
        (a/f).write_text('stage-a\n');git(a,'add',f)
    if kind!='staged':(a/f).write_text('base\n' if kind=='undo' else 'work-a\n')
    if kind in ('mixed','sync'):
        (a/'notes.md').write_text('notes-a\n');(a/'only-a.tmp').write_text('generated\n')
    record={'case':kind,'a':snap(a)}
    try:
        if kind=='sync':v('slot','sync','a')
        v('slot','remove','a')
        b=Path(v('slot','create','b'))
        record['b']=snap(b)
        record['reused']=a==b
        record['fresh_clean']=record['b']['work']=='base' and record['b']['index']=='base' and not record['b']['new'] and not record['b']['porcelain'] and record['b']['ref']
        v('slot','remove','b','--drop')
        back=Path(v('slot','create','a'));record['resume']=snap(back)
        record['content_ok']=all(record['resume'][k]==record['a'][k] for k in ('work','new','ref'))
        record['index_ok']=record['a']['index']==record['resume']['index']
        v('slot','remove','a','--drop')
    except ValueError as err:record['refusal']=str(err)
    record['host_ok']=(h/f).read_text()=='base\n' and git(h,'show',':'+f)=='base'
    for task in ['a','b']:
        if sp.run([exe,'slot','path',task],cwd=h,env=e,capture_output=True).returncode==0:
            v('slot','remove',task,'--no-capture','--drop')
    return record
if __name__=='__main__':
    for exe in sys.argv[1:]:
        sha=hashlib.sha256(Path(exe).read_bytes()).hexdigest()
        for i in range(int(os.getenv('REPS','3'))):
            for kind in ('unstaged','staged','both','mixed','sync','undo'):
                with tempfile.TemporaryDirectory(dir=Path(exe).resolve().parents[2]) as d:
                    print(json.dumps(dict(binary=sha,version=Path(exe).resolve().parents[1].name,round=i,**probe(str(Path(exe).resolve()),Path(d),kind))),flush=True)

