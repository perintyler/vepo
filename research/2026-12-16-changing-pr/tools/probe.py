"""Rental only. Constructed late writer. No locks, commits, staging or live leases."""
from pathlib import Path
import subprocess as sp,os,sys,json,hashlib,stat
R=Path.cwd().resolve()
assert R.name.startswith('changing-pr-') and R.name.endswith('.noindex')
V=R/'target/debug/vepo'
sha=lambda data:hashlib.sha256(data).hexdigest()
observe="""from pathlib import Path
import os,sys,json,hashlib,subprocess
p=Path.cwd()
f=p/'GOAL.md'
s=p.stat()
v=[str(p),s.st_dev,s.st_ino,oct(f.lstat().st_mode),hashlib.sha256(f.read_bytes()).hexdigest(),subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()]
print(json.dumps(v))
if len(sys.argv)>1:
 with open(sys.argv[1],'a') as out: print(json.dumps(v),file=out)
"""
for first,second,late in [('alpha','beta',True),('beta','alpha',True),('alpha','beta',False)]:
    d=R/(sys.argv[1]+first+'-'+str(late))
    d.mkdir()
    for k in ['home','temp','pool','data']: (d/k).mkdir()
    env=dict(HOME=str(d/'home'),TMPDIR=str(d/'temp'),VEPO_DATA_DIR=str(d/'data'),VEPO_SKELETON_DIR=str(d/'pool'),VEPO_NO_SHIM='1',PATH='/usr/bin:/bin:/usr/sbin:/sbin',GIT_CONFIG_NOSYSTEM='1')
    repo=d/'repo'
    sp.run(['git','clone','-q','-b','main',str(R/'fixture.bundle'),str(repo)],env=env,check=True)
    def cmd(*args,stdin=None,required=True):
        ps=sp.run([V,*args],cwd=repo,env=env,text=True,input=stdin,capture_output=True,timeout=45)
        print('cmd',args[:3],ps.returncode,ps.stdout.strip(),ps.stderr.strip()[:400])
        if required: ps.check_returncode()
        return ps
    print('CASE',first,second,'late',late)
    original=(repo/'GOAL.md').read_bytes()
    print('expected',sha(original),sha(b'beta\n'),sha(b'late\n'))
    cmd('init')
    for name in ['alpha','beta']: cmd('new',name)
    cmd('edit','beta','GOAL.md','--stdin',stdin='beta\n')
    before=cmd('run',first,'--','python3','-I','-B','-c',observe)
    slot=Path(json.loads(before.stdout)[0]).resolve()
    assert (d/'pool') in slot.parents
    p=slot/'GOAL.md'
    marker=slot/'.vepo-slot-applied'
    print('release',sha(p.read_bytes()),'applied',marker.read_text() if marker.exists() else None)
    assert stat.S_ISREG(p.lstat().st_mode)
    if late:
        p.write_bytes(b'late\n')
        print('injected',sha(p.read_bytes()))
    after=cmd('run',second,'--','python3','-I','-B','-c',observe,required=False)
    print('final',sha(p.read_bytes()),'dirty',(slot/'.vepo-slot-dirty').exists(),'quarantine',(slot/'.vepo-slot-quarantined').exists())
    if first=='alpha' and late:
        record=d/'seen'
        cmd('compare','alpha','beta','--json','--','python3','-I','-B','-c',observe,str(record),required=False)
        print('observed',record.read_text() if record.exists() else 'missing')
        for n in ['alpha','beta']:
            saved=sp.run([V,'read',n,'GOAL.md'],cwd=repo,env=env,capture_output=True,check=True)
            print('read',n,sha(saved.stdout))
