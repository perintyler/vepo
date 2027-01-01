"""Fixed external checks. Invoked with -I -B once per independently materialized attempt."""
import json, pathlib, os, sys, runpy, subprocess, traceback, hashlib
root=pathlib.Path.cwd()
sys.path.insert(0,str(root))
payload=json.load(sys.stdin)
kind=payload['task']
def outcome(fn):
    try:
        return fn()
    except Exception as e:
        return type(e).__name__

def measure():
    if kind=='dashboard':
        import contextlib, io
        out=io.StringIO()
        with contextlib.redirect_stdout(out):
            runpy.run_path('dashboard.py')
        trips=json.loads(out.getvalue())
        coverage=sorted([page,panel] for page,panels in trips for panel in panels)
        return dict(requests=len(trips),coverage=coverage)
    if kind=='invoice':
        import invoice
        assert pathlib.Path(invoice.__file__).resolve()==root/'invoice.py'
        subject=invoice
        if not hasattr(invoice,'display'):
            import screen
            display=screen.display
        else:
            display=invoice.display
        donor=outcome(lambda:exec(payload['tests'],{}) or 'pass')
        return dict(donor=donor,outputs={str(t):[subject.charge(t),display(t)] for t in payload['inputs']},
                    available=(root/'test_invoice.py').is_file())
    if kind=='plans':
        def observe(p):
            res=subprocess.run(['git','check-ignore','-q','--no-index','--',p],capture_output=True)
            assert res.returncode in (0,1),res.stderr
            return res.returncode==0
        return {p:observe(p) for p in payload['inputs']}
    sys.path.insert(0,str(root/'src'))
    import packaging.version as v
    assert pathlib.Path(v.__file__).resolve()==root/'src/packaging/version.py'
    if kind=='independent':
        import packaging.direct_url as u
        assert pathlib.Path(u.__file__).resolve()==root/'src/packaging/direct_url.py'
        def parse(p):
            u.DirectUrl.from_dict({'url':p,'dir_info':{}})
            return 'accepted'
        return dict(versions={repr(x):outcome(lambda:str(v.Version(x))) for x in [None,1,b'1','1.2','a?']},
                    urls={p:outcome(lambda:parse(p)) for p in ['file:relative','file:///tmp/app','file://localhost','https://example.org/app']})
    if kind=='hash':
        ctx=dict(Version=v.Version,_TrimmedRelease=v._TrimmedRelease)
        exec(compile(payload['tests'],'<pinned upstream tests>','exec'),ctx)
        names=sorted(n for n in ctx if n.startswith('test_trimmed_release_hash'))
        assert len(names)==2
        def lookup(warm):
            x=v.Version('1.0')
            if warm: hash(x)
            y=v._TrimmedRelease(x)
            return {x:True}[y] and y in {x}
        return dict(upstream={n:outcome(lambda:ctx[n]() or 'pass') for n in names},
             ordinary=outcome(lambda:v.Version('1.0') in {v.Version('1.0')}),
             cold=outcome(lambda:lookup(False)),warm=outcome(lambda:lookup(True)),
             pre=outcome(lambda:str(v.Version.from_parts(release=(1,),pre=(1,1)))),
             valid=outcome(lambda:str(v.Version.from_parts(release=(1,),pre=('a',1)))))
    raise ValueError(kind)

try:
    result=measure()
    assertions={}
    for name,code in payload.get('proposals',{}).items():
        ctx={}
        exec(compile(code,'<reviewed-example>','exec'),ctx)
        assertions[name]=outcome(lambda:ctx['test_reviewed_example']() or 'pass')
    print(json.dumps(dict(observed=result,replay=assertions),sort_keys=True))
except Exception as e:
    print(json.dumps(dict(unknown=type(e).__name__,detail=str(e)[:250])))
