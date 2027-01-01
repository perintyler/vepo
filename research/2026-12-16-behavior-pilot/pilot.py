"""Bounded remote study. Use the fresh, pinned sources specified in REPLAY.md."""
from pathlib import Path
import sys, tempfile, os, itertools, time, hashlib, json, ast, stat, shutil, subprocess, difflib
import source_invoice as iv, heldout
D=Path(__file__).resolve().parent
V=D/'repo/target/release/vepo'
READER=D/'adapter/target/release/pilot-view'
PIN='6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b'
FIX='a33b2941bf334823ab48b059611158d37da5846e'
HOLD='d5fedc90bba333ed0962ba5dfb7072d38f2c1d84'
EARLY='9a11fba3d53215dc2ff08d8e9d0d5780c08fbe8f'
LAB=['dashboard','invoice']
def sha(x): return hashlib.sha256(x).hexdigest()
def dump(x): return json.dumps(x,sort_keys=True,separators=(',',':'))
def dig(x): return sha(dump(x).encode())
def now(): return time.perf_counter()
def ms(t): return round((now()-t)*1000,2)
def allsets(s,limit=None): return [''.join(a) for i in range(len(s)+1 if limit is None else limit+1) for a in itertools.combinations(s,i)]
def write(p,obj): p.write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
def call(root,*cmd,stdin=None,ok=(0,),extra=None):
    env=dict(PATH=os.environ['PATH'],HOME=str(home),TMPDIR=str(home),GIT_CONFIG_NOSYSTEM='1',
             GIT_AUTHOR_NAME='Pilot',GIT_COMMITTER_NAME='Pilot',GIT_AUTHOR_EMAIL='pilot@example.invalid',
             GIT_COMMITTER_EMAIL='pilot@example.invalid',GIT_AUTHOR_DATE='2026-12-15T00:00:00+0000',
             GIT_COMMITTER_DATE='2026-12-15T00:00:00+0000',VEPO_DATA_DIR=str(home/'events'),VEPO_NO_SHIM='1',VEPO_EVENTS='off')
    r=subprocess.run(cmd,cwd=root,env={**env,**(extra or {})},input=stdin,capture_output=True,timeout=100)
    if r.returncode not in ok: raise RuntimeError((cmd[:5],r.returncode,r.stderr[-430:]))
    return r

def git(root,*cmd,**opts): return call(root,'git',*cmd,**opts).stdout
def rev(root,x): return git(root,'rev-parse',x).decode().strip()
def v(root,*cmd,**opts): return call(root,V,*cmd,**opts).stdout.decode()
def get(root,oid,path): return git(root,'show',oid+':'+path)
def manifest(root):
    found={}
    for directory,dirs,names in os.walk(root,followlinks=False):
        if Path(directory)==root and '.git' in dirs: dirs.remove('.git')
        for name in names+[d for d in dirs if (Path(directory)/d).is_symlink()]:
            p=Path(directory)/name
            key=p.relative_to(root).as_posix()
            st=p.lstat()
            if stat.S_ISLNK(st.st_mode):
                mode='120000'; body=os.fsencode(os.readlink(p))
            else:
                assert stat.S_ISREG(st.st_mode)
                mode='100755' if st.st_mode&0o111 else '100644';body=p.read_bytes()
            found[key]=[mode,sha(body)]
    return found
def base_files(root,oid):
    listing=git(root,'ls-tree','-rz',oid).rstrip(b'\0').split(b'\0')
    items=[]
    for line in listing:
        desc,p=line.split(b'\t',1); mode,t,blob=desc.decode().split()
        assert t=='blob' and mode in ('100644','100755','120000')
        items.append((p.decode(),mode,blob))
    buf=git(root,'cat-file','--batch',stdin=''.join(i[2]+'\n' for i in items).encode())
    pos=0; m={}
    for p,mode,blob in items:
        j=buf.index(b'\n',pos); h,t,n=buf[pos:j].decode().split(); pos=j+1; n=int(n)
        assert blob==h and t=='blob'
        m[p]=[mode,sha(buf[pos:pos+n])];pos+=n+1
    return m
def changed(m,patch):
    m=dict(m)
    for p,body in patch.items():
        if body is None: del m[p]
        else: m[p]=['100644',sha(body)]
    return m
def delta_manifest(a,b):
    return {p:[a.get(p),b.get(p)] for p in sorted(a.keys()|b.keys()) if a.get(p)!=b.get(p)}

def fixture(task):
    """Expected changes come from literal fixture bytes or historical source blobs."""
    tests=''; truth={}; inputs=[]; held=[]; history={}
    if task=='dashboard':
        spec=json.loads((D/'rollback.json').read_text())
        seed=spec['base_files']; variants={k:{p+'.py':'value = '+repr(on)+'\n'} for k,(p,off,on) in spec['changes'].items()}
        groups=['ABCD','ABC','ABD','ACD','BCD','AB','AC','BC','']
    elif task=='invoice':
        seed={**iv.BASE,**iv.FUTURE,'screen.py':'from meter import seconds\ndef display(ms): return seconds(ms)\n'}
        candidate=(D/'heldout.py').read_text().split('GIT_RULE')[0]
        variants={'T':iv.ACTOR,'C':iv.SIBLINGS['ceil'],'A':iv.SIBLINGS['adjust'],'E':iv.SIBLINGS['enable'],
              'X':iv.SIBLINGS['special_case'],'D':iv.SIBLINGS['delete_test'],'I':iv.SIBLINGS['broken_import'],
              'L':{'invoice.py':'def charge(ms): return 3 * ((ms + 59999) // 60000)\n'},
              'O':{'invoice.py':candidate.replace('ms // 1_000','(ms % 86400000) // 1_000')},'H':{'invoice.py':candidate}}
        # D is a candidate deletion of the in-tree copy. The selected test lives outside.
        groups=allsets('TC AE'.replace(' ',''))+['TX','TD','TI','L','H','CL','O']
        inputs=[0,1,999,1000,1001,59999,60000,60001,119999,120001,3600001]
        held=[1501,59998,60002,120000,3599999,3600000,86400001]
        tests=iv.FUTURE['test_invoice.py']
    else:
        origin=D/('repo' if task=='plans' else 'packaging')
        anchor={'plans':PIN,'independent':EARLY,'hash':HOLD}[task]
        assert rev(origin,anchor)==anchor
        seed=None
        if task=='plans':
            src=get(origin,anchor,'.gitignore').decode()
            def policy(k):
                return {'.gitignore':('research/\n' if 'R' in k else '')+src+(
                    '/plans/\n' if 'P' in k else 'plans/\n' if 'N' in k else heldout.GIT_RULE+'\n' if 'H' in k else '')}
            variants={k:policy(k) for k in 'PNRH'}
            groups=['','P','N','R','PR','NR','H','HR']
            truth={k:policy(k) for k in groups if k}
            inputs=['plans/brief.md','README.md','src/lib.rs','pkg/plans/a.md','samples/plans/notes.md','research/log.md']
            held=['plans','plans/','plans/nested/brief.md','docs/plans/demo.md','myplans/brief.md','lib/research/a.md']
        else:
            vp='src/packaging/version.py'
            groups=['','A','B','AB']
            if task=='hash':
                a='9d4927b661d44a5a74d31890c9a777838fe31760';b=FIX
                text=get(origin,b,'tests/test_version.py').decode()
                tests='\n\n'.join(ast.get_source_segment(text,f) for f in ast.parse(text).body if isinstance(f,ast.FunctionDef) and f.name.startswith('test_trimmed_release_hash'))
                assert tests.count('def test_trimmed_release_hash')==2
                needle='            self._key_cache = version._key_cache\n'
                original=get(origin,anchor,vp).decode()
                assert original.count(needle)==1
                variants={'A':{vp:get(origin,a,vp)},'B':{vp:original.replace(needle,needle+'            self._hash_cache = version._hash_cache\n')}}
            else:
                a='d3e7f5d96da0c27103324cb9fb349b54e753a877';b='a0661b5f5c8838af81c5098b2a564e62852decb4'
                du='src/packaging/direct_url.py'
                variants={'A':{vp:get(origin,a,vp)},'B':{du:get(origin,b,du)}}
            assert rev(origin,a+'^')==anchor and rev(origin,b+'^')==a
            truth['AB']={path:get(origin,b,path) for path in set(variants['A'])|set(variants['B'])}
            history={'A':a,'B':b}
    def encode(d):return {p:x.encode() if isinstance(x,str) else x for p,x in d.items()}
    changes={k:encode(p) for k,p in variants.items()}
    refs={k:encode(truth[k]) if k in truth else {p:x for c in k for p,x in changes[c].items()} for k in groups}
    return dict(origin=None if seed is not None else origin,anchor=None if seed is not None else anchor,
                seed=seed,changes=changes,expected=refs,groups=groups,inputs=inputs,held=held,tests=tests,history=history)

def setup(t,fx):
    root=home/t;root.mkdir()
    if fx['origin']:
        git(root,'clone','-q','--local','--no-checkout',fx['origin'],'.')
        git(root,'checkout','-q','--detach',fx['anchor'])
    else:
        git(root,'init','-q','-b','main')
        for p,x in fx['seed'].items():(root/p).write_text(x)
        (root/'smoke.sh').write_text('#!/bin/sh\nexit 0\n');(root/'smoke.sh').chmod(0o755)
        (root/'alias').symlink_to('smoke.sh')
        git(root,'add','-f','--','.');git(root,'commit','-qm','pilot-fixture')
    return root

def pin_git(root,base,changes):
    result={'':base}
    for k,edits in changes.items():
        idx=dict(GIT_INDEX_FILE=str(home/('index-'+k)))
        git(root,'read-tree',base,extra=idx)
        for path,data in edits.items():
            if data is None:git(root,'update-index','--force-remove','--',path,extra=idx)
            else:
                blob=git(root,'hash-object','-w','--stdin',stdin=data).strip().decode()
                git(root,'update-index','--add','--cacheinfo','100644,'+blob+','+path,extra=idx)
        tree=git(root,'write-tree',extra=idx).decode().strip()
        result[k]=git(root,'commit-tree',tree,'-p',base,'-m','pilot '+k).strip().decode()
    return result
def pin_vepo(root,base,changes):
    v(root,'init');v(root,'new','seed')
    for k,edits in changes.items():
        name='sibling-'+k.lower()
        v(root,'new',name)
        for p,data in edits.items():
            if data is None:v(root,'rm',name,p)
            else:v(root,'edit',name,p,'--stdin',stdin=data)
    return pins(root,base)
def pins(root,base):
    table=json.loads(v(root,'status','--json'))['deltas']
    assert all(i['base_oid']==base and not i['conflicts'] and len(i['id'])==64 for i in table)
    return {'' if i['name']=='seed' else i['name'].split('-')[1].upper():i['id'] for i in table if i['name']=='seed' or i['name'].startswith('sibling-')}

def combine(root,method,key,frozen):
    if len(key)<2: return frozen[key]
    if method=='vepo':
        name='trial-'+key.lower()
        res=call(root,V,'compose',*(frozen[c] for c in key),'--as',name,'--fail-on-conflict',ok=(0,2))
        if res.returncode: return None
        return next(i['id'] for i in json.loads(v(root,'status','--json'))['deltas'] if i['name']==name)
    curr=frozen[key[0]]
    for k in key[1:]:
        res=call(root,'git','merge-tree','--write-tree',curr,frozen[k],ok=(0,1))
        if res.returncode:return None
        tree=res.stdout.splitlines()[0].decode()
        curr=git(root,'commit-tree',tree,'-p',curr,'-p',frozen[k],'-m','combination').strip().decode()
    return curr

def project(root,method,base,oid,dest):
    index=dict(GIT_INDEX_FILE=str(dest.parent/'idx'))
    git(root,'read-tree',base if method=='vepo' else oid,extra=index)
    git(root,'checkout-index','-a','--prefix='+str(dest)+'/',extra=index)
    if method=='vepo':
        files=json.loads(call(root,READER,oid,base,dest).stdout)
        assert sorted(files)==sorted(manifest(dest)), 'unexpected Vepo path set'

def choose(task,data,inputs):
    if task=='plans':
        samples={k:data[k] for k in ['P','N','PR','NR']}
        paths=[p for p in inputs if not p.startswith('research/')]
    elif task=='invoice':
        samples={k:data[k]['outputs'] for k in ['TC','TAE','L','CL']}
        paths=[str(p) for p in inputs]
    elif task=='independent':
        return {'input':'Version(None), valid version and absolute file URL'}, {'version':"""def test_reviewed_example():
    from packaging.version import Version, InvalidVersion
    from packaging.direct_url import DirectUrl
    for invalid in (None, 1, b'1'):
        try:
            Version(invalid)
        except InvalidVersion:
            continue
        raise AssertionError(invalid)
    assert str(Version('1.2')) == '1.2'
    DirectUrl.from_dict({'url': 'file:///tmp/app', 'dir_info': {}})
"""}
    elif task=='hash':
        return {'input':'dictionary and set lookups before and after hash caching'}, {'lookup':"""def test_reviewed_example():
    from packaging.version import Version, _TrimmedRelease
    for warm in (False, True):
        version = Version('1.0')
        if warm:
            hash(version)
        trimmed = _TrimmedRelease(version)
        assert {version: 1}[trimmed] == 1
        assert trimmed in {version}
"""}
    else:return {},{}
    groups={}
    for k,row in samples.items():
        fingerprint=dump([row[p] for p in paths])
        groups.setdefault(fingerprint,[]).append(k)
    rows=[samples[g[0]] for g in groups.values()]
    # Prefer a readable path or a duration with at least one full second.
    def score(p):
        out=[dump(r[p]) for r in rows]
        return [max(out.count(o) for o in out), (len(p),p) if task=='plans' else (int(p)<1000,int(p))]
    p=min(paths,key=score)
    info=dict(input=p,groups=list(groups.values()),largest=score(p)[0],tested=paths,outputs=[r[p] for r in rows])
    if len(groups)==1:return info,{}
    if task=='plans':
        def code(answer):
            return f"""def test_reviewed_example():
    import subprocess
    from pathlib import Path
    root = Path(__file__).resolve().parents[1] if '__file__' in globals() else Path.cwd()
    for path, expected in [('plans/brief.md', True), ('README.md', False),
                           ('src/lib.rs', False), ({p!r}, {answer})]:
        result = subprocess.run(['git', 'check-ignore', '--no-index', '-q', '--', path], cwd=root)
        assert result.returncode == (0 if expected else 1), path
"""
        return info,{'visible':code(False),'ignored':code(True)}
    def bill(seconds):
        return f"""def test_reviewed_example():
    import invoice
    if hasattr(invoice, 'display'):
        display = invoice.display
    else:
        from screen import display
    for duration, expected in {iv.HOLDOUT+[(60001,6)]!r}:
        assert invoice.charge(duration) == expected, duration
    assert invoice.charge({p}) == 3
    assert display({p}) == {seconds}
"""
    return info,{'whole':bill(1),'started':bill(2)}

def run_task(task,out):
    global home
    with tempfile.TemporaryDirectory(dir=D) as tmp:
        home=Path(tmp)
        fx=fixture(task)
        root=setup(task,fx)
        base=rev(root,'HEAD')
        m=base_files(root,base)
        assert m==manifest(root)
        groups=fx['groups']
        if task not in LAB:assert len(groups)<=12 and len(fx['changes'])<=4
        summary=dict(task=task,base=base,base_digest=dig(m),history=fx['history'],inputs=fx['inputs'],held=fx['held'],
                     check=sha((D/'probe.py').read_bytes()),tests=fx['tests'],groups=groups,setup={},pins={},questions={},skipped=[],
                     changes={k:delta_manifest(m,changed(m,p)) for k,p in fx['changes'].items()})
        log=out/(task+'.jsonl')
        meta=out/(task+'.json')
        def save():write(meta,summary)
        combined={}
        for method,fn in [('git',pin_git),('vepo',pin_vepo)]:
            load=os.getloadavg(); t=now()
            frozen=fn(root,base,fx['changes'])
            assert frozen.keys()==set(fx['changes'])|{''}
            summary['setup'][method]=dict(ms=ms(t),load=load)
            summary['pins'][method]=frozen
            combined[method]={}
        save()
        def verify():
            assert rev(root,'HEAD')==base and pins(root,base)==summary['pins']['vepo']
            assert not git(root,'diff','--name-only',base)
        def attempt(method,key,n,proposals):
            start=now()
            row=dict(task=task,method=method,key=key,attempt=n,load=os.getloadavg(),base=base,executed=False)
            try:
                verify()
                if method=='ordinary':
                    oid=base
                else:
                    if key not in combined[method]:
                        combined[method][key]=combine(root,method,key,summary['pins'][method])
                    oid=combined[method][key]
                row['id']=oid
                if not oid:
                    row['conflict']=True
                    return {}
                with tempfile.TemporaryDirectory(dir=home) as td:
                    dest=Path(td)/'tree'; dest.mkdir()
                    project(root,method,base,oid,dest)
                    patch=fx['expected'][key]
                    if method=='ordinary':
                        for p,x in patch.items():
                            if x is None:(dest/p).unlink()
                            else:(dest/p).write_bytes(x)
                    expected=changed(m,patch); got=manifest(dest)
                    row.update(expected=dig(expected),actual=dig(got))
                    if expected!=got:
                        row['wrong_tree']=delta_manifest(expected,got)
                        raise RuntimeError(row['wrong_tree'])
                    if task=='plans':git(dest,'init','-q')
                    data=dict(task=task,inputs=fx['inputs']+fx['held'],tests=fx['tests'],proposals=proposals)
                    row.update(payload=dig(data),prepare_ms=ms(start),executed=True)
                    t=now()
                    raw=call(dest,sys.executable,'-I','-B',D/'probe.py',stdin=dump(data).encode()).stdout
                    row.update(check_ms=ms(t),**json.loads(raw))
                    assert manifest(dest)==expected
                    return row.get('observed',{})
            except Exception as e:
                row['error']=str(e)[:600]
                raise
            finally:
                row['ms']=ms(start)
                with log.open('a') as f:print(dump(row),file=f)
        if task not in LAB:attempt('ordinary','PR' if task=='plans' else 'AB',1,{})
        results={'git':{},'vepo':{}}; proposals={}
        for n in [1,2]:
            for i,key in enumerate(groups):
                for method in (['git','vepo'] if (i+n)%2 else ['vepo','git']):
                    if n==2 and combined[method][key] is None:continue
                    result=attempt(method,key,n,proposals.get(method,{}))
                    if combined[method][key] is None:
                        summary['skipped'].append([method,key,'structural conflict'])
                    if n==1:results[method][key]=result
                    elif result!=results[method][key]:summary['skipped'].append([method,key,'unstable'])
            if n==1:
                for method,data in results.items():
                    q,tests=choose(task,data,fx['inputs'])
                    summary['questions'][method]=q
                    proposals[method]=tests
                    for name,s in tests.items():
                        path='tests/test_pilot_'+task+'.py'
                        diff=''.join(difflib.unified_diff([],s.splitlines(True),fromfile='/dev/null',tofile='b/'+path))
                        git(root,'apply','--check','-',stdin=diff.encode())
                        (out/(task+'-'+method+'-'+name+'.diff')).write_text(diff)
                assert proposals['git']==proposals['vepo']
                summary['views']=combined
                save()
        verify()
        summary['stable_refs']=True
        save()
        print(task,summary['skipped'],summary['questions']['git'],flush=True)

if __name__=='__main__':
    assert __debug__ and Path(os.environ['D'])==D and D.name.endswith('.noindex')
    out=D/sys.argv[1];out.mkdir()
    for task in sys.argv[2:]:run_task(task,out)
