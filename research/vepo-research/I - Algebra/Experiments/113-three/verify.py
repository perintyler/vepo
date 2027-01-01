from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="982ba1a83544637dfb40233e1398e800fb5c9d716f8544893a77828b9f4b79cb"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='1f42c45ce9b2858e5703e81d969adc70d87afc186a35b652363107cd09f953a2'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('THREE.md','three.py','test_three.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
