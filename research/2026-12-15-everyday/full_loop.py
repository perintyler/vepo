"""Disposable cold and retained worktree loop. Reads cached fixtures, writes only private scratch."""
import argparse, hashlib, json, os, platform, shutil, subprocess as sp, sys, time, tempfile, threading, random, statistics
from pathlib import Path
import bench_guard
from isolation import env
def require(ok,why):
    if not ok:raise RuntimeError(why)
def digest(b):return hashlib.sha256(b).hexdigest()
def call(p,*a,allow=False):
    r=sp.run(a,cwd=p,env=E,capture_output=True,timeout=150)
    if r.returncode and not allow:raise RuntimeError(str(a[0:3])+': '+(r.stderr+r.stdout).decode(errors='replace')[-650:])
    return r.stdout
def git(p,*a):return call(p,'git',*a)
def clone(src,dst):
    if sys.platform=='darwin':call(T,'cp','-cR',src,dst)
    else:call(T,'cp','-a','--reflink=auto',src,dst)
def status(p):return git(p,'status','--porcelain=v1','--untracked-files=all')
def prepare():
    global E,H,F,ORIG,HEAD,EXE,TEST
    H=T/'base';H.mkdir();E=env(T);E.update(CI='1',NO_COLOR='1',TZ='UTC')
    F=('lib/crc/gen_crc64table.c' if K else 'packages/shared/__tests__/escapeHtml.spec.ts')
    HEAD=git(FIX,'rev-parse','HEAD').strip()
    git(H,'init','-qb','main')
    for n in ('pack','info'):(H/'.git/objects'/n).rmdir()
    (H/'.git/objects').rmdir()
    clone(FIX/'.git/objects',H/'.git/objects')
    if (FIX/'.git/shallow').exists():shutil.copy(FIX/'.git/shallow',H/'.git/shallow')
    git(H,'reset','--hard',HEAD)
    with (H/'.git/info/exclude').open('a') as out:out.write('\n.vepo/\n')
    clone(FIX/'node_modules',H/'node_modules')
    global PACKAGES
    PACKAGES=sorted(x.relative_to(FIX) for x in FIX.glob('packages/*/node_modules'))
    require(len(PACKAGES)==11, 'Expected 11 prepared subdirectories')
    for sub in PACKAGES:clone(FIX/sub,H/sub)
    ORIG=(H/F).read_bytes()
    EXE={k:str(B/'out-{}'.format(n)/'release/vepo') for k,n in [('main','src'),('preview','candidate')] if k in methods}
    for x in EXE.values():require(Path(x).exists(),x)
    if EXE:call(H,next(iter(EXE.values())),'init')
    require(status(H)==b'',str(status(H)[:320]))
    TEST=compile_run(H) if K else None
def compile_run(p):
    call(p,'cc','-O1',F,'-o',T/'crc')
    out=call(p,T/'crc')
    require(b'crc64nvmetable[256]' in out and len(out)>9000,'invalid generator')
    return out
def focused(p):
    if K:
        got=compile_run(p)
        require(got==TEST+b'VEPO-DAILY\n','wrong CRC output')
    else:
        out=call(p,'node_modules/.bin/vitest','run',F,'--reporter=verbose')
        require(b'VEPO-DAILY' in out and b'passed' in out,'vitest did not execute added test: '+str(out[-240:]))
def sample(stop,samples):
    # Sample child process trees and daemons whose arguments point to this unique trial.
    while not stop.wait(.15):
        try:
            rows=sp.check_output(['ps','-axo','pid=,ppid=,rss=,args='],text=True,errors='replace').splitlines()
            vals=[r.split(None,3) for r in rows if len(r.split(None,3))==4]
            pids={str(os.getpid())}|{p for p,pp,r,a in vals if str(T)+'/' in a}
            for _ in range(5):pids|={p for p,pp,r,a in vals if pp in pids}
            samples.append(sum(int(r) for p,pp,r,a in vals if p in pids and not a.startswith('ps -axo')))
        except Exception: pass
def run(m,i):
    v=m in EXE; wt=m=='wt'; sparse=m=='sparse'; tuned=m in ('tuned','sparse')
    E.clear();E.update(env(T));E.update(CI='1',NO_COLOR='1',TZ='UTC')
    pool=T/(m+str(i)+'.noindex')
    E.update(VEPO_SKELETON_DIR=str(pool),VEPO_CACHE_DIR=str(pool/'cache'),VEPO_INDEX_DIR=str(pool/'index'))
    row=dict(method=m,round=i,ms={},checks=[],errors=[])
    durations=row['ms']
    def timed(key,fn,*args):
        t=time.monotonic_ns()
        try:return fn(*args)
        finally:durations[key]=round((time.monotonic_ns()-t)/1e6,3)
    def test(cond,label):
        if not cond:row['errors'].append(label)
        else:row['checks'].append(label)
    def slot(*a):return call(H,EXE[m],'slot',*a)
    def create(n):
        if v:return Path(slot('create',n).decode().strip())
        if wt:p=Path(json.loads(call(H,'wt','switch','--create',n,'--no-cd','--format','json'))['path'])
        else:
            p=T/n
            git(H,'worktree','add','-q',*(['--no-checkout'] if sparse else []),'-b',n,p,'HEAD')
            if sparse:
                git(p,'sparse-checkout','set','--cone','lib')
                git(p,'checkout','-q',n)
        for sub in [Path('node_modules')]+PACKAGES:
            if m=='private':clone(H/sub,p/sub)
            else:(p/sub).symlink_to(H/sub,target_is_directory=True)
        return p
    def cleanup(n,p):
        if v:slot('remove',n,'--drop')
        elif wt:call(H,'wt','remove',n,'--foreground','--force','--force-delete')
        else:
            git(H,'worktree','remove','--force',p)
            git(H,'branch','-D',n)
    def second(n,p):
        if v:return Path(slot('create',n).decode().strip())
        if m=='fresh':
            shutil.rmtree(p/'node_modules');clone(H/'node_modules',p/'node_modules')
        git(p,'switch','-q','-c',n,'main')
        return p
    def switch(n,p):
        if v:return Path(slot('path',n).decode().strip())
        if wt:return Path(json.loads(call(H,'wt','switch',n,'--no-cd','--format','json'))['path'])
        return p  # Git callers can retain a path at zero cost.
    def setup_git(val):
        for k in ['core.untrackedCache','core.preloadIndex','feature.manyFiles']:
            git(H,'config',k,val)
        if sys.platform=='darwin':git(H,'config','core.fsmonitor',val)
    if tuned:setup_git('true')
    if wt:call(H,'wt','--version')
    samples=[];stop=threading.Event();tr=threading.Thread(target=sample,args=(stop,samples),daemon=True)
    n=m+str(i)+'a'; n2=m+str(i)+'b'
    staged=ORIG+b'\n// daily staged\n'
    if K:
        work=staged.replace(b'return 0;',b'puts("VEPO-DAILY"); return 0;')
    else:work=staged+b"\ntest('VEPO-DAILY', () => { expect(escapeHtml('<')).toBe('&lt;') })\n"
    require(work!=staged,'missing test change')
    tr.start()
    try:
        p=timed('open',create,n)
        require(p.is_relative_to(T) and p!=H,'unexpected path')
        first=timed('first_status',status,p)
        test(not first,'clean');test((p/F).read_bytes()==ORIG,'base_bytes')
        test(git(p,'rev-parse','HEAD').strip()==HEAD,'base_ref')
        if not K:test((p/'node_modules/.bin/vitest').exists(),'deps')
        def edit():
            (p/F).write_bytes(staged);git(p,'add',F);(p/F).write_bytes(work);(p/'daily-note.md').write_text('scratch\n')
        timed('edit_stage',edit)
        dirty=timed('dirty_status',status,p)
        test(set(dirty.splitlines())=={b'MM '+F.encode(),b'?? daily-note.md'},'dirty')
        test(b'VEPO-DAILY' in timed('diff',git,p,'diff','--',F),'diff')
        test(b'daily staged' in timed('cached_diff',git,p,'diff','--cached','--',F),'staged_diff')
        timed('test',focused,p)
        probe=Path('node_modules/.pnpm/.vepo-daily-probe')
        row['package_dirs']=sum((p/sub).exists() for sub in PACKAGES)
        row['pnpm_link']=(p/'node_modules/.pnpm').is_symlink()
        row['pnpm_shared']=os.path.samefile(p/'node_modules/.pnpm',H/'node_modules/.pnpm')
        test(row['package_dirs']==11,'package_dirs')
        if m in ('private','main','preview'):
            (p/probe).write_text('private')
            test(not (H/probe).exists(),'deps_private')
        test(timed('away',status,H)==b'' and (H/F).read_bytes()==ORIG and not (H/'daily-note.md').exists(),'independent_host')
        back=timed('lookup',switch,n,p)
        test(back==p,'same_path')
        test(timed('return_status',status,back)==dirty,'dirty_return')
        test((back/F).read_bytes()==work and (back/'daily-note.md').read_bytes()==b'scratch\n','work_return')
        test(git(back,'show',':'+F)==staged,'index_return')
        # The fixture changes are intentionally discarded after verification, identically on all paths.
        def discard():
            git(p,'restore','--staged','--worktree','--',F);(p/'daily-note.md').unlink()
        timed('discard',discard)
        test(not status(p),'restored')
        if v:timed('park',cleanup,n,p)
        q=timed('reuse',second,n2,p)
        test(not timed('reuse_status',status,q),'reuse_clean')
        test((q/F).read_bytes()==ORIG and git(q,'show',':'+F)==ORIG,'reuse_bytes')
        row['same_directory']=p==q
        row['dependency_marker_retained']=(q/probe).exists()
        if tuned and sys.platform=='darwin':git(q,'fsmonitor--daemon','stop')
        timed('remove',cleanup,n2,q)
        if not v:timed('drop_old',git,H,'branch','-D',n)
        test(not status(H) and git(H,'rev-parse','HEAD').strip()==HEAD,'host_final')
        if v:test(not slot('ls').strip() or n.encode() not in slot('ls'),'released')
        else:test(not q.exists(),'removed')
    except Exception as err:
        row['errors'].append(str(err).replace(str(T),'$TRIAL')[:720])
        if v:
            for a in [n,n2]:call(H,EXE[m],'slot','remove',a,'--no-capture','--drop',allow=True)
    finally:
        stop.set();tr.join()
        if tuned:
            if sys.platform=='darwin':call(H,'git','fsmonitor--daemon','stop',allow=True)
            for k in ['core.untrackedCache','core.preloadIndex','feature.manyFiles','core.fsmonitor']:call(H,'git','config','--unset',k,allow=True)
    row['sampled_peak_kib']=max(samples,default=None)
    row['samples']=len(samples)
    if v and pool.exists():
        def disk():return int(call(T,'du','-sk',pool).split()[0])
        row['pool_kib']=disk()
        t=time.monotonic()
        while time.monotonic()-t<3:
            active=any((str(pool)+'/') in s and 'vepo' in s for s in sp.check_output(['ps','-axo','args='],text=True,errors='replace').splitlines())
            if not active:break
            time.sleep(.1)
        row['pool_process_wait_ms']=round((time.monotonic()-t)*1000,2)
        row['pool_process_present']=active
        if not active:shutil.rmtree(pool)
    return row

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('base',type=Path);ap.add_argument('fixture',choices=['vue','linux']);ap.add_argument('output',type=Path)
    ap.add_argument('-n',type=int,default=3);ap.add_argument('--methods',nargs='+');ap.add_argument('--offset',type=int,default=0)
    args=ap.parse_args()
    B=args.base.resolve()
    K=args.fixture=='linux'
    FIX=Path.home()/'.cache/vepo-bench/fixtures'/args.fixture
    methods=args.methods or (['git','tuned','wt','main','preview']+(['sparse'] if K else []))
    dest=args.output.with_suffix('.jsonl');dest.touch(exist_ok=False)
    s=bench_guard.Session('everyday-loop',disk_paths=[B]).begin()
    meta=dict(fixture=args.fixture,platform=platform.platform(),versions={},methods=methods,n=args.n,harness=digest(Path(__file__).read_bytes()))
    code='error'
    try:
        with tempfile.TemporaryDirectory(dir=B) as tmp:
            T=Path(tmp);prepare()
            meta['fixture_id']=HEAD.decode()
            meta['versions']={k:[call(H,v,'--version').decode().strip(),digest(Path(v).read_bytes())] for k,v in EXE.items()}
            meta['git']=git(H,'--version').decode().strip()
            if 'wt' in methods:meta['wt']=call(H,'wt','--version').decode().strip()
            if not K:meta['node']=call(H,'node','--version').decode().strip()
            for i in range(args.offset,args.offset+args.n):
                order=methods[i%len(methods):]+methods[:i%len(methods)]
                if i%2:order=list(reversed(order))
                for j,m in enumerate(order):
                    if j or i!=args.offset:time.sleep(6 if K else 2)
                    r=run(m,i)
                    with dest.open('a') as f:print(json.dumps(r),file=f)
                    print(i,m,r['ms'].get('open'),r['ms'].get('first_status'),r['ms'].get('test'),r['errors'],flush=True)
                    if r['errors']:raise SystemExit(2)
        code=0
    finally:
        meta['guard']=s.finish(code)
        args.output.with_suffix('.json').write_text(json.dumps(meta,indent=2)+'\n')

