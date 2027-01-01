"""Run from assigned Slot only. Offline. All generated trees live in a temporary directory."""
import csv,hashlib,os,re,subprocess,sys,tempfile
from pathlib import Path
D=Path(__file__).resolve().parents[1]
T=D/'tools'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
py=[sys.executable,'-B']
def check(path,*args):
    a=subprocess.check_output(args)
    assert (D/path).read_bytes()==a, path
def rows(p):
    with (D/p).open() as f: yield from csv.DictReader(f,delimiter='\t')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not sys.flags.optimize
for line in (D/'inputs/anchors.txt').read_text().splitlines():
    oid,tree,digest,*ps=line.split()
    assert hashlib.sha256(subprocess.check_output(['git','cat-file','commit',oid])).hexdigest()==digest
    assert subprocess.check_output(['git','show','-s','--format=%T %P',oid],text=True).split()==[tree,*ps]
assert subprocess.check_output(['git','merge-base','7f0ad9d2','6b09f9c6'],text=True).strip().startswith('866f930d')
total=0
gone=[]
for r in rows('inputs/manifest.tsv'):
    total+=1
    if r['frozen']!='-': assert sha(D/r['frozen'])==r['sha256']
    if '--origins' in sys.argv:
        p=Path(r['origin'])
        if not p.exists() or sha(p)!=r['sha256']:gone.append(str(p))
print('records',total,'origin check',gone if '--origins' in sys.argv else 'omitted')
for line in (D/'evidence/locks.txt').read_text().splitlines():
    digest,path=line.split('  ',1)
    p=Path(path)
    assert sha(p)==digest
    arm='X' if p.parent.name=='experiment' else 'Y'
    assert sha(D/'adjudication/blind'/(arm+p.name))==digest
assert sha(D/'protocol.md')==(D/'notes/log.md').read_text().splitlines()[1].split()[0]
for i,edits in enumerate((['M','MP','PL'],['LW'],['WC']),1):
    check('experiment/'+str(i)+'.tsv',*py,T/'map.py',*edits)
check('evidence/plain.txt','bash',T/'plain.sh')
if '--origins' in sys.argv and not gone:check('evidence/tests.tsv',*py,T/'inventory.py')
with tempfile.TemporaryDirectory() as t:
    os.environ['DEST']=t
    check('evidence/trees.txt',*py,T/'trees.py')
    check('evidence/conflicts.txt',*py,T/'combine.py',t)
    check('evidence/follow.txt',*py,T/'follow.py',t)
    check('evidence/check.txt',*py,T/'check.py',t)
check('adjudication/ledger.tsv',*py,T/'ledger.py')
for r in rows('adjudication/ledger.tsv'):
    for key in ['evidence','baseline_source','experiment_source']:
        assert r[key]=='-' or (D/r[key]).is_file()
    assert re.fullmatch('[0-9a-f]{40}',r['tree'])
print('Git anchors, locked answers, prototype, plain script, typed trees, conflicts, manifests, probe and ledger OK')
count=0
for f in D.rglob('*.md'):
    for p in re.findall(r'\]\(([^ )]+)\)',f.read_text()):
        if p.startswith(('http','#')): continue
        assert (f.parent/p.split('#')[0]).is_file(),(f,p)
        count+=1
print('local markdown links checked',count)
if (D/'SHA256SUMS').exists():
    for line in (D/'SHA256SUMS').read_text().splitlines():
        digest,path=line.split('  ',1)
        assert sha(D/path)==digest,path
    print('archive checksums OK')
