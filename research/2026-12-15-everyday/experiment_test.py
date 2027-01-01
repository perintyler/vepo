"""Run ordinary and no-capture release against the scratch experiment in temporary repos only."""
from pathlib import Path
import json,os,subprocess as sp,sys,tempfile,hashlib
from isolation import env

def case(exe,d,kind,guard):
    h=d/'host';h.mkdir();e=env(d)
    def cmd(p,*a,fail=True):
        r=sp.run(a,cwd=p,capture_output=True,env=e,timeout=60)
        if fail and r.returncode:raise RuntimeError(r.stderr.decode()[-500:].replace(str(d),'$HOME'))
        return r
    def git(p,*a):return cmd(p,'git',*a).stdout
    def v(*a):return cmd(h,exe,'slot',*a).stdout.decode().strip()
    git(h,'init','-qb','main')
    (h/'a.txt').write_text('base\n');(h/'b.txt').write_text('unchanged\n')
    (h/'.gitignore').write_text('.vepo/\n')
    git(h,'add','.');git(h,'commit','-qm','base')
    pin=git(h,'rev-parse','HEAD').strip()
    base=git(h,'rev-parse','HEAD^{tree}').strip()
    cmd(h,exe,'init')
    a=Path(v('create','alpha'))
    if kind in ('partial','staged','undo','private_commit'):
        (a/'a.txt').write_text('staged in alpha\n');git(a,'add','a.txt')
        if kind=='partial':(a/'a.txt').write_text('working in alpha\n')
        if kind=='undo':(a/'a.txt').write_text('base\n')
        if kind=='private_commit':git(a,'commit','-qm','local test')
    elif kind=='added':
        (a/'new.txt').write_text('staged in alpha\n');git(a,'add','new.txt')
    elif kind=='removed':git(a,'rm','-q','a.txt')
    elif kind=='rename':git(a,'mv','a.txt','renamed.txt')
    elif kind=='dirty':(a/'a.txt').write_text('unstaged\n')
    elif kind!='clean':raise ValueError(kind)
    def snapshot(p):
        return (git(p,'rev-parse','HEAD').strip(),git(p,'ls-files','--stage','-z'),
                {f.name:f.read_bytes() for f in p.glob('*.txt')})
    before=snapshot(a)
    # A controlled test of refusal vs unconditional release, not a race-safe fix.
    idx=cmd(a,'git','diff','--no-ext-diff','--no-textconv','--ignore-submodules=none',
            '--cached','--quiet',pin,'--',fail=False).returncode
    assert a.is_relative_to(d) and a!=h
    remove=cmd(h,exe,'slot','remove','alpha',*(['--no-capture'] if guard else []),fail=False)
    refuse=bool(remove.returncode)
    result={'case':kind,'no_capture':guard,'reason':remove.stderr.decode().replace(str(d),'$TEST')[-300:],'version':exe.parents[1].name,'refuse':refuse,'index_diff':idx}
    try:
        if refuse:assert Path(v('path','alpha'))==a
        b=Path(v('create','beta'))
        result.update(same_dir=a==b,clean=not git(b,'status','--porcelain'),work_ok=snapshot(b)[2]==snapshot(h)[2],
                      head_ok=git(b,'rev-parse','HEAD').strip()==pin,index_ok=git(b,'write-tree').strip()==base)
        # Would a routine commit of an unrelated file in beta contain alpha's work?
        (b/'b.txt').write_text('only beta\n');git(b,'add','b.txt')
        tree=git(b,'write-tree').strip()
        result['would_commit']=git(b,'diff','--name-only',base,tree).decode().splitlines()
        git(b,'restore','--staged','--worktree','--','b.txt')
        if refuse:result['a_preserved']=snapshot(a)==before
        result['host_ok']=git(h,'write-tree').strip()==base and git(h,'rev-parse','HEAD').strip()==pin and not git(h,'status','--porcelain')
    except RuntimeError as err:result['error']=str(err)
    finally:
        # Only synthetic data in this disposable fixture. Restore its known base for cleanup.
        if refuse:git(a,'reset','--mixed',pin)
        for name in ['beta','alpha']:
            if cmd(h,exe,'slot','path',name,fail=False).returncode==0:
                cmd(h,exe,'slot','remove',name,'--no-capture','--drop',fail=False)
    return result

if __name__=='__main__':
    for x in sys.argv[1:]:
        exe=Path(x).resolve()
        for guard in (False,True):
            for kind in ('clean','dirty','staged','partial','undo','added','removed','rename','private_commit'):
                with tempfile.TemporaryDirectory(dir=exe.parents[2]) as tmp:
                    result=case(exe,Path(tmp),kind,guard)
                print(json.dumps(result),flush=True)

