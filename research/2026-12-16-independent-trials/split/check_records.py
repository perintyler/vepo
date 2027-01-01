"""Validate preserved outputs without executing candidate code."""
import hashlib, json, re
from pathlib import Path
D=Path(__file__).resolve().parent
E=D/'evidence'
manifest=json.loads((D/'trees.json').read_text())
def read(name):
    return (E/(name+'.log')).read_text()
for line in (E/'records.sha256').read_text().splitlines():
    digest,name=line.split('  ')
    assert hashlib.sha256((E/name).read_bytes()).hexdigest()==digest
for name in ['trees.json','patches.sha256','prepare.py','run.py','env.sh']:
    assert hashlib.sha256((D/name).read_bytes()).hexdigest()+'  '+name in read('system')
trace='\n'.join(read(f) for f in ['progress','resumed','extra'])
data={}
for line in trace.splitlines():
    if line.startswith('PREPARED'):
        _,case,oid,n,*_=line.split()
        assert manifest[case]['tree']==oid and len(manifest[case]['sources'])==int(n)
    elif line.startswith('RESULT'):
        _,file,rc,_=line.split(' ',3)
        assert file.startswith(case+'-') and 'START '+file+' cargo test' in trace
        assert file not in data
        data[file]=int(rc)
def report(label,passed,failed=0,compile_error=False):
    content=read(label)
    assert data.pop(label+'.log')==(101 if failed or compile_error else 0)
    hits=re.findall(r'^test ([^ ]+) \.\.\. (ok|FAILED|ignored)$',content,re.M)
    assert len([n for n,s in hits if s=='ok'])==passed,label
    assert len([n for n,s in hits if s=='FAILED'])==failed,label
    assert len([n for n,s in hits if s=='ignored'])==int(label.endswith('-project'))
    if not compile_error:
        assert 'test result:' in content
    print(label,passed,'passed',failed,'failed','(compile refused)' if compile_error else '')
    return {n for n,s in hits}
f=report('F-boundary',3)
w=report('W-race',12)
assert sum(x.startswith('workspace_publication::') for x in w)==7
p=report('P-compose',3)
assert 'tests::pinned_composition_keeps_order_and_ignores_later_ref_moves' in p
r=report('solo-boundary',7)
old=report('oldRebase-boundary',0,7)
assert r==old and all(n.startswith('rebase_links::') for n in r)
assert report('early-boundary',10)==r|f
v=report('V-boundary',40)
assert f<=v and not v&r
assert report('R-boundary',47)==report('full-boundary',47)==r|v
assert report('F-changed',5)==report('V-changed',5)==report('full-changed',5)
assert report('V-project',151)==report('full-project',151)
assert report('V-compat',19)==report('full-compat',19)
assert report('R-rebase',10)==report('full-rebase',10)==report('solo-rebase',10)==report('early-rebase',10)
assert report('full-race',12)==report('noLock-race',8,4)==w
assert read('noLock-race').count('GC finished before release=true')==4
assert 'blob not found' in read('noLock-race')
assert report('full-compose',3)==p
report('T-race',0,1)
assert 'missing workspace-blob' in read('T-race')
report('noP-boundary',0,0,True)
assert all(pattern in read('noP-boundary') for pattern in ['E0425','E0599','compose_pinned','pin_inputs'])
assert not data
print('All 25 execution records accounted for, including four negative controls.')
