from pathlib import Path
import sys,hashlib,re,json,subprocess,csv
from trees import D
S=Path(sys.argv[1])
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
for f in sorted((D/'evidence').glob('*inputs*.log')):
    n=f.name[0]
    errs=[]
    for l in f.read_text().splitlines():
        h,p=l.split()
        target=S/n/p
        if f.name=='C-control-inputs.log' and '/tests/' not in p: target=S/'W'/p
        if f.name=='U-red-inputs.log': target=S/'ctrlU'/p
        if not target.exists() or sha(target)!=h:errs.append(p)
    print(f.name,len(f.read_text().splitlines()),'differ',errs)
for l in (D/'evidence/remote-inputs.txt').read_text().splitlines():
    h,p=l.split()
    assert sha(S/p)==h
print('remote hash rows OK')
names=[]
for n in 'MPLWCUJ':
    test=S/n/'crates/vepo-cli/tests/verification_boundary.rs'
    modules=re.findall(r'(?m)^mod (\w+);',test.read_text())
    assert sorted(modules)==sorted(p.stem for p in test.with_suffix('').glob('*.rs'))
    methods=[]
    for m in [test]+[test.with_suffix('')/(mod+'.rs') for mod in modules]:
        methods+=re.findall(r'(?m)^fn (\w+)\(\) \{',m.read_text())
    assert set(names)<=set(methods)
    print(n,'modules',modules,'literal free fn() count',len(methods),'removed',set(names)-set(methods))
    names=methods
for n in 'LWCUJ':
    x=Path('crates/vepo-cli/tests/verification_boundary/rebase_links.rs')
    assert sha(S/n/x)==sha(S/'L'/x)
for n in 'WCUJ':
    x=Path('crates/vepo-cli/tests/verification_boundary/warm_pool.rs')
    assert sha(S/n/x)==sha(S/'W'/x)
for n in 'CUJ':
    x=Path('crates/vepo-cli/tests/verification_boundary/capture_save.rs')
    assert sha(S/n/x)==sha(S/'C'/x)
for p in ('crates/vepo-cli/src/main.rs','crates/vepo-cli/src/verify_engine.rs'):
    assert len({sha(S/n/p) for n in 'LWCUJ'})==1
for n in 'GBCUJ':
    print(n,'versus G',[(p.relative_to(S/n).as_posix()) for p in sorted((S/n).rglob('*')) if p.is_file() and (not (S/'G'/p.relative_to(S/n)).exists() or sha(p)!=sha(S/'G'/p.relative_to(S/n)))])
s=(D/'evidence/probe.log').read_text()
base=subprocess.check_output(['git','show','6e7706bc:GOAL.md'])
a,b,t=[hashlib.sha256(x).hexdigest() for x in (base,b'beta\n',b'late\n')]
cases=s.split('CASE ')[1:]
assert len(cases)==3
for ix,case in enumerate(cases):
    runs=[json.loads(l.split(') 0 ',1)[1].split('] ',1)[0]+']') for l in case.splitlines() if l.startswith("cmd ('run'") and ') 0 [' in l]
    assert all(row[3]=='0o100644' and row[-1]=='6e7706bc43c27200ed0b28f182b3e361439aa524' for row in runs)
    if ix in [0,2]:
        assert runs[0][:3]==runs[1][:3] and [r[4] for r in runs]==[a,b] and 'final '+b+' dirty False' in case
        assert 'release '+a+' applied None' in case
    else:
        assert len(runs)==1 and 'unexpected Slot contents' in case and 'final '+t+' dirty True' in case
        assert 'release '+b+' applied GOAL.md' in case
    assert ('injected '+t in case)==(ix!=2)
m=json.loads(s.split("cmd ('compare', 'alpha', 'beta') 0 ",1)[1].split('observed ')[0])
obs=[json.loads(x) for x in s.split('observed ',1)[1].splitlines()[:2]]
assert obs[0][:3]!=obs[1][:3] and [x[4] for x in obs]==[a,b]
for i,x in enumerate(m['matrix']):
    assert x['outcome']=='pass' and m['candidates'][i]['delta_id']==x['impl_delta_id']
assert 'read alpha '+a in s and 'read beta '+b in s
print('constructed cases, observed identities, typed inputs, read hashes and matrix OK')
