"""Measure existing Vepo event logging using paired CLI invocations. No Vepo source changes."""
from pathlib import Path
import json, math, os, random, statistics, subprocess, tempfile, time
vepo=Path.home()/'src/target/release/vepo'
out=Path.home()/'reports'/'changed'
out.mkdir(exist_ok=True)
seed=12015
rng=random.Random(seed)
def stats(vals):
    return {'median_ms':round(statistics.median(vals),4),'p95_ms':round(sorted(vals)[math.ceil(len(vals)*.95)-1],4)}
def ci(deltas):
    draws=sorted(statistics.median(rng.choices(deltas,k=len(deltas))) for _ in range(2000))
    return [round(draws[i],4) for i in [50,1949]]
with tempfile.TemporaryDirectory() as directory:
    root=Path(directory)
    repo=root/'repo'
    repo.mkdir()
    env={'HOME':str(root),'PATH':os.environ['PATH'],'VEPO_DATA_DIR':str(root/'data'),'GIT_CONFIG_NOSYSTEM':'1'}
    def run(args,mode='on'):
        e=dict(env,VEPO_EVENTS=mode)
        start=time.perf_counter_ns()
        p=subprocess.run(args,env=e,cwd=repo,capture_output=True)
        elapsed=(time.perf_counter_ns()-start)/1e6
        if p.returncode:
            raise RuntimeError((args,p.returncode,p.stdout[:350],p.stderr[:850]))
        return elapsed,p.stdout
    run(['git','init','-q'])
    (repo/'x.txt').write_text('start\n')
    run(['git','add','x.txt'])
    run(['git','-c','user.email=test@example.invalid','-c','user.name=Test','commit','-qm','fixture'])
    run([vepo,'init'])
    _,where=run([vepo,'slot','create','worker'])
    slot=Path(where.decode().strip())
    assert (slot/'x.txt').read_text()=='start\n'
    def log_size():
        return sum(p.stat().st_size for p in (root/'data/events').glob('*.jsonl'))
    results={}
    try:
        for name,args in [('project',['slot','sync','worker']),('capture',['slot','sync','worker'])]:
            sequence=[['off','on'],['on','off']]*60
            rng.shuffle(sequence)
            rows=[]
            for order in [['on','off'],['off','on']]*4+sequence:
                r={'order':order}
                for mode in order:
                    before=(slot/'x.txt').read_text().strip()
                    assert before in ('start','other')
                    after='other' if before=='start' else 'start'
                    if name=='project':
                        run([vepo,'edit','worker','x.txt','--replace',before,'--with',after],'off')
                        assert (slot/'x.txt').read_text().strip()==before
                    else:
                        (slot/'x.txt').write_text(after+'\n')
                    mark=log_size()
                    ms,_=run([vepo,*args],mode)
                    r[mode]=ms
                    r[mode+'_bytes']=log_size()-mark
                    assert (slot/'x.txt').read_text().strip()==after
                    _,actual=run([vepo,'read','worker','x.txt'],'off')
                    assert actual.strip().decode()==after
                rows.append(r)
            rows=rows[8:]
            (out/(name+'-pairs.json')).write_text(json.dumps(rows,indent=1)+'\n')
            diffs=[x['on']-x['off'] for x in rows]
            results[name]={'pairs':len(rows),'off':stats([x['off'] for x in rows]),'on':stats([x['on'] for x in rows]),'paired_median_ms':round(statistics.median(diffs),4),'paired_bootstrap_95_ms':ci(diffs),'positive_event_bytes_on':sum(x['on_bytes']>0 for x in rows),'positive_event_bytes_off':sum(x['off_bytes']>0 for x in rows),'median_bytes_on':statistics.median(x['on_bytes'] for x in rows)}
            print(name,results[name],flush=True)
            (out/'logging.json').write_text(json.dumps(results,indent=2)+'\n')
    finally:
        run([vepo,'slot','remove','worker'])

