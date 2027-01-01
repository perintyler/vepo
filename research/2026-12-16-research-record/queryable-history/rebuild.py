"""Rebuild the archived observations from the separately preserved Track A logs.
Adapted from the recovered archive() parser. No candidate execution."""
import csv,hashlib,io,sys,re
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parent/'track-a/research/2026-12-15-architecture-review'
stages={'M':'milestone-1','MP':'private-execution','MPL':'link-rebase','MPLW':'warm-pool'}
def archive():
    for f in sorted(p.relative_to(root).as_posix() for name in [*stages.values(),"evidence"] for p in (root/name).glob("*.log")):
        if not f.endswith('.log'): continue
        folder,name=f.split('/')
        s=(root/f).read_bytes().decode(errors='replace')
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
            s=(root/path).read_bytes().decode()
            cases=re.findall(r'^test (\S+) \.\.\.',s,re.M)
            failed=set(re.findall(r"^thread '([^']+)' .*panicked",s,re.M))
            totals=re.findall(r'^test result: \w+\. (\d+) passed; (\d+) failed; 0 ignored',s,re.M)
            assert len(cases)==sum(int(a)+int(b) for a,b in totals),path
            assert len(failed)==sum(int(b) for a,b in totals) and failed<=set(cases),path
            for case in cases:
                yield state,'debug','focus-'+folder,case,'fail' if case in failed else 'pass',path
    for state,folder in list(stages.items())+[('W-draft','warm-pool')]:
        path=folder+('/workspace-artifact-regression.log' if state=='W-draft' else '/workspace-final.log')
        s=(root/path).read_bytes().decode()
        cases=re.findall(r'^test (\S+) \.\.\. (ok|ignored|FAILED)',s,re.M)
        totals=re.findall(r'^test result: \w+\. (\d+) passed; (\d+) failed; (\d+) ignored',s,re.M)
        assert len(cases)==sum(int(n) for t in totals for n in t),path
        for case,status in cases:
            yield state,'debug','workspace',case,{'ok':'pass','ignored':'skip','FAILED':'fail'}[status],path


if __name__=="__main__":
    rows=list(archive())
    data=io.StringIO(newline='')
    w=csv.writer(data)
    w.writerow('state,profile,suite,probe,result,source'.split(','))
    w.writerows(rows)
    raw=data.getvalue().encode()
    print(len(rows),'rows from',len({r[-1] for r in rows}),'logs,',len(raw),'bytes')
    if len(rows)!=3116 or len(raw)!=369206: raise ValueError("Expected historical count and size")
    for p in {r[-1] for r in rows}:
        f=root/p
        hashes=(root/'SHA256SUMS').read_text().splitlines()
        digest=hashlib.sha256(f.read_bytes()).hexdigest()
        if not any(line.split()[0]==digest and line.split()[-1].removeprefix('./')==p for line in hashes): raise ValueError('Archive hash mismatch '+p)
    dest=here/'archive-rebuilt.csv'
    if '--save' in sys.argv:dest.write_bytes(raw)
    assert dest.read_bytes()==raw
    print('Verified archived row replay. No original CSV checksum available.')
