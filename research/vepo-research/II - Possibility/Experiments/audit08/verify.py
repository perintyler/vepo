"""Verify the eight frozen experiments and compare research sources at the saved head."""
import csv,hashlib,json,re,subprocess as sp
from pathlib import Path
root=Path(__file__).resolve().parent.parent
program=root.parent
head='c79b78c288302b3704439df8ea4c6734a1cd63fc8156aa15ddedcca960e8c7ae'
runs=['cut01','rank02','pivot03','suite04','exchange05','degree06','cover07','side09']
ledger=list(csv.DictReader((program/'LEDGER.csv').open()))
for name in runs:
    run=root/name
    for manifest in ('FREEZE','EVIDENCE.sha256'):
        lines=(run/manifest).read_text().splitlines()[int(manifest=='FREEZE'):]
        for line in lines:
            sha,filename=line.split('  ',1)
            assert hashlib.sha256((run/filename).read_bytes()).hexdigest()==sha,(name,filename)
    assert set(p.name for p in run.iterdir())=={l.split('  ',1)[1] for l in lines}|{'FREEZE','EVIDENCE.sha256','REPORT.md'}
    actors=[row['role'] for row in ledger if row['attempt']==name]
    assert 'lead' in actors and len(actors)>1
    print(name,len(lines),actors,hashlib.sha256((run/'REPORT.md').read_bytes()).hexdigest())
for i,name in enumerate(('cut01','cover07'),1):
    receipt=json.loads((program/'Outbox'/f'round-{i:03d}.json').read_text())
    assert receipt['run']==name and receipt['sha256']==hashlib.sha256((root/name/'REPORT.md').read_bytes()).hexdigest()
for name,files in [('cut01',['interval.py','test_search.py','selected.txt']),
                    ('rank02',['README.md','rank.py','test_rank.py','rank854.txt','rank1430.txt','rank3702.txt'])]:
    for f in files:
        path=Path('research/possibility')/f
        assert (root/name/f).read_bytes()==path.read_bytes()==sp.check_output(['vepo','read',head,str(path)])
        assert path.is_file() and not path.is_symlink() and path.stat().st_mode & 0o111==0
        print(path,oct(path.stat().st_mode & 0o777))
for f in ('base.rs','head.rs'):
    ref='d6036f206787580a4b0f6d8548b43e1579589ecf' if f.startswith('base') else '576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a'
    assert (root/'cut01'/f).read_bytes()==sp.check_output(['vepo','read',ref,'crates/vepo-direct/src/source.rs'])
assert json.loads(sp.check_output(['vepo','op','log','-l','1','--ref','vfr-1219-possibility','--json']))[0]['new_delta_id']==head
print('verified',head)
