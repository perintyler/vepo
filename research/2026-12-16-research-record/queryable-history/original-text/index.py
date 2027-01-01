"""Offline reader. Only trusted, synthetic logs from this notebook. Never runs a candidate."""
from trees import z, here, stages, digest, hashes
from collections import Counter
import re, json, csv, sqlite3, sys

def check():
    count=0
    for prefix in ['']+[f+'/' for f in stages.values()]:
        for path,h in hashes(prefix+'SHA256SUMS').items():
            if prefix+path in z.namelist():
                assert digest(z.read(prefix+path))==h
                count+=1
    print(count,'archive checksum matches')
    for group in ('out','next'):
        for line in (here/group/'SHA256SUMS').read_text().splitlines():
            h,path=line.split('  ')
            assert digest((here/group/path).read_bytes())==h
        env=(here/group/'environment.txt').read_text()
        names={'m.patch':'milestone-1/local.patch','MPL.patch':'link-rebase/local.patch',
               'MPLW.patch':'warm-pool/local.patch'}
        for h,name in re.findall(r'^([a-f0-9]{64})  (.+)$',env,re.M):
            raw=(here/name).read_bytes() if (here/name).is_file() else z.read(names.get(name,'evidence/'+name))
            assert digest(raw)==h,name

def archive():
    for f in sorted(z.namelist()):
        if not f.endswith('.log'): continue
        folder,name=f.split('/')
        s=z.read(f).decode(errors='replace')
        # Cases with explicit fixture provenance. Never attach later coverage to an earlier build.
        if re.search(r'^Ran \d+ tests? in',s,re.M):
            if folder=='evidence':
                state='D' if name.startswith(('combined','merged')) else 'B'
            elif folder=='warm-pool':
                state={'baseline.log':'MPL','handoff-before.log':'MPL','compare-probe.log':'D',
                       'handoff-compare.log':'D'}.get(name,'MPLW')
            elif name=='baseline-chain.log': state='MP'
            else: state={v:k for k,v in stages.items()}[folder]
            profile='release' if folder=='evidence' and name!='debug.log' else 'debug'
            tests=re.findall(r'^test_(\w+) \(\w+\.(\w+)\) \.\.\. (.*)$',s,re.M)
            failures=set(re.findall(r'^FAIL: test_(\w+)',s,re.M))
            assert len(tests)==int(re.search(r'^Ran (\d+)',s,re.M)[1]) and 'ERROR:' not in s,f
            assert len(failures)==sum(map(int,re.findall(r'failures=(\d+)',s))),f
            for key,suite,line in tests:
                if name=='fresh.log': suite='Fresh'
                status='skip' if line.startswith('skipped') else 'fail' if key in failures else 'pass'
                yield state,profile,suite,key,status,f
    # Filtered tests on earlier production code can contain newer test files.
    for folder,entries in [
        ('milestone-1','B:control-final M:patched-final'),
        ('private-execution','M:before MP:focused-final'),
        ('link-rebase','MP:red-final MPL:focused'),
        ('warm-pool','MPL:red-final D:compare MPLW:focused-final')]:
        for spec in entries.split():
            state,name=spec.split(':')
            path=folder+'/'+name+'.log'
            s=z.read(path).decode()
            cases=re.findall(r'^test (\S+) \.\.\.',s,re.M)
            failed=set(re.findall(r"^thread '([^']+)' .*panicked",s,re.M))
            totals=re.findall(r'^test result: \w+\. (\d+) passed; (\d+) failed; 0 ignored',s,re.M)
            assert len(cases)==sum(int(a)+int(b) for a,b in totals),path
            assert len(failed)==sum(int(b) for a,b in totals) and failed<=set(cases),path
            for case in cases:
                yield state,'debug','focus-'+folder,case,'fail' if case in failed else 'pass',path
    for state,folder in list(stages.items())+[('W-draft','warm-pool')]:
        path=folder+('/workspace-artifact-regression.log' if state=='W-draft' else '/workspace-final.log')
        s=z.read(path).decode()
        cases=re.findall(r'^test (\S+) \.\.\. (ok|ignored|FAILED)',s,re.M)
        totals=re.findall(r'^test result: \w+\. (\d+) passed; (\d+) failed; (\d+) ignored',s,re.M)
        assert len(cases)==sum(int(n) for t in totals for n in t),path
        for case,status in cases:
            yield state,'debug','workspace',case,{'ok':'pass','ignored':'skip','FAILED':'fail'}[status],path

def pairs(lines):
    started={}
    done=set()
    for raw in lines:
        r=json.loads(raw)
        uid=r['id']
        if r['phase']=='start':
            assert uid not in started and uid not in done
            started[uid]=r
        else:
            assert r['phase']=='finish' and uid in started and r['result'] in ('pass','fail','error')
            done.add(uid)
            yield started.pop(uid),r
    assert not started, 'incomplete attempt'

def active():
    for group in ('out','next'):
        d=here/group
        for a,b in pairs((d/'attempts.jsonl').read_text().splitlines()):
            state=a['state']
            build=(d/(state+'.build')).read_text()
            assert build.splitlines()[0].split()[1]==a['tree'] and a['binary']+'  ../'+state+'\n' in build
            assert a['environment']==digest((d/'environment.txt').read_bytes())
            for name,sha in a['harness'].items():
                data=(here/name).read_bytes() if name.startswith('collect') else z.read('evidence/'+name)
                assert digest(data)==sha
            path=group+'/'+a['id']+'.log'
            data=(here/path).read_bytes()
            assert digest(data)==b['log']
            # Only top-level JSON records emitted by the collector.
            rows=[json.loads(line) for line in data.decode().splitlines() if line.startswith('{"')]
            def cmds(cmd): return [r for r in rows if r.get('args',[None])[0]==cmd]
            verify=[r for r in cmds('verify') if '--json' in r['args']]
            v=json.loads(verify[-1]['stdout']) if verify else {}
            land=cmds('land')
            changed=land[0]['head']!=next(r['head_before'] for r in rows if 'head_before' in r) if land else None
            key=a['case']
            obs=None
            if key in ('queue_write','queue_preserve','preserve','control','verify_distinct_delta_isolation'):
                q=cmds('queue')
                if q: assert json.loads(q[0]['stdout'])['accepted']==['a']
                obs=bytes.fromhex(json.loads(cmds('logs')[-1]['stdout'])['src/task.txt'][1]).decode().strip()
            if key.startswith('one_shot_'):
                obs=cmds('read')[-1]['stdout'].strip()
            if key=='ignored_delete':
                obs='still present' if 'src/other.txt' in json.loads(cmds('logs')[-1]['stdout']) else 'absent'
            if key=='rebase_link':
                obs=json.loads(cmds('logs')[-1]['stdout'])['src/also'][0]
            if key=='three_reads':
                obs=' / '.join(r['stdout'].strip() for r in cmds('run')[1:])
            if key=='cache_becomes_tracked':
                assert cmds('read')[-1]['stdout']=='tracked'
                obs=cmds('logs')[-1]['stdout'].strip()
            if key=='late':
                e=next(r for r in rows if 'after' in r)
                obs=e['after'].strip()+'/'+(e['child'] or 'refused')
            if key.startswith('transition'):
                u,w=[json.loads(r['stdout']) for r in cmds('run')]
                assert (u[0][1:]!=w[0][1:])==a['fresh'] and (u[0][0]!=w[0][0])==a['fresh']
                obs=('different' if a['fresh'] else 'same')+' '+json.dumps(w[1:])
            yield (group,state,'new' if a['fresh'] else 'shared',key,b['result'],obs,
                   v.get('exit_code'),v.get('runner_mutated_inputs'),land[0]['rc'] if land else None,
                   changed,path,a['tree'],a['binary'],digest(json.dumps(a['harness'],sort_keys=True).encode()),a['environment'])
    data=(here/'retry.txt').read_bytes().splitlines(True)
    assert digest(b''.join(data[:-1]))==data[-1].decode().split()[0]
    ids=json.loads(data[0])
    for name,h in ids.items():
        if name=='MPLW': assert h in (here/'next/MPLW.build').read_text()
        else: assert digest(z.read('evidence/'+name) if name=='slot_correctness.py' else (here/name).read_bytes())==h
    assert data[3]==b'pass\n'
    first,second=map(json.loads,data[1:3])
    assert first['rc']==1 and second['rc']==0 and first['after']==second['after']=='late\n'
    yield ('retry','MPLW','shared','retry','pass','late/refused then base',None,None,None,None,'retry.txt',
           (here/'next/MPLW.build').read_text().split()[1],ids['MPLW'],ids['retry.py'],ids['next/environment.txt'])

def table(db,name,cols,rows,save):
    db.execute('create table '+name+' ('+cols+')')
    db.executemany('insert into '+name+' values ('+','.join('?' for x in cols.split(','))+')',rows)
    if save:
        with (here/(name+'.csv')).open('w',newline='') as out:
            w=csv.writer(out)
            w.writerow(cols.split(','))
            w.writerows(db.execute('select * from '+name))

def load(save=False):
    if not __debug__: raise RuntimeError('assertions required')
    check()
    db=sqlite3.connect(':memory:')
    table(db,'archive','state,profile,suite,probe,result,source',archive(),save)
    table(db,'active','batch,state,pool,probe,result,observed,verify_rc,mutated,land_rc,moved,source,tree,binary,harness,environment',active(),save)
    return db

if __name__=='__main__':
    db=load('--save' in sys.argv)
    for arg in sys.argv[1:] or ['select count(*) from archive','select count(*) from active']:
        if arg=='--save':continue
        cur=db.execute(arg)
        print(*[c[0] for c in cur.description],sep='\t')
        for r in cur:print(*['-' if c is None else c for c in r],sep='\t')
