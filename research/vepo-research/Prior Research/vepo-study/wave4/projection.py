"""Validate a declared observation model against independently executed full mixes.

Run in each study directory on Python 3.13. The session, common sources and
environment are fixed for this replay. No cross-session or production trust.
"""
from check import *
from queries import rank
from collections import Counter
SCOPES={'P':'P','R':'R','B':'B','Q':'QB','cross':'QB'}
def signature(row):
    return (row['n'],len(row['failed']),len(row['errors']),row['skipped'])
def projected(model,suite,mask):
    with tempfile.TemporaryDirectory() as name:
        d=Path(name)
        items=[]
        for c in SCOPES[suite]:
            t=model+('4' if mask>>list(files).index(c)&1 else '1')
            author=who(t,c)
            for f in paths(c):
                p=base/'code'/author/f
                if p.exists():items.append(p)
        if 'Q'in SCOPES[suite]:
            items.extend(base/'base'/f for f in ['queue_bench.py','queue_verify.py','queue_cases.py'])
        if suite=='cross':
            items.extend([base/'cross.py',base/'held/held_Q.py'])
            targets={'cross':'cross'}
        else:
            items.append(base/'held'/('held_'+suite+'.py'))
            targets={'held'+suite:'held_'+suite,'new'+suite:'test_evidence_'+suite}
        items.append(base/'suite.py')
        for p in items:shutil.copy(p,d/p.name)
        source="""import json,resource
from suite import run
rows={k:run([t]) for k,t in %r.items()}
u=resource.getrusage(resource.RUSAGE_SELF)
print(json.dumps([rows, u.ru_utime+u.ru_stime, u.ru_maxrss]))"""%targets
        result=sp.run([sys.executable,'-B','-c',source],cwd=d,env=dict(os.environ,PYTHONPATH=''),text=True,timeout=30,capture_output=True,check=True)
        rows,cpu,rss=json.loads(result.stdout)
        return dict(rows={k:signature(v) for k,v in rows.items()},cpu=cpu,rss=rss,
            inputs={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in items})
def experiment():
    grades=read('grades')
    out={}
    for m in ('sol','luna'):
        observed={}
        for group,scope in SCOPES.items():
            bits=sum(1<<list(files).index(c)for c in scope)
            for x in range(16):
                key=group+'-'+str(x&bits)
                if key not in observed:observed[key]=projected(m,group,x&bits)
                actual=grades[m+'-mix-'+str(x)][0]
                for label,pred in observed[key]['rows'].items():
                    assert pred==signature(actual[label]),(m,x,label,pred,signature(actual[label]))
        # Drop the load checker from the reporting scope as a falsification control.
        cross=[ok(grades[m+'-mix-'+str(x)][0]['cross'])for x in range(16)]
        wrong=sum(cross[x]!=cross[x&2]for x in range(16))
        out[m]=dict(projected=observed,full_groups=80,checked_outcomes=144,
                    skipped_groups=80-len(observed),omit_load_errors=wrong)
    return out
if __name__=='__main__':
    d=experiment()
    save('projection.json',d)
    print({k:(v['skipped_groups'],v['omit_load_errors'])for k,v in d.items()})
