from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="dd75586ebb86dab0ef9605cdac6387554efa3940d68b2e28917e493f5c4dd699"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='e4c2ab9308c42f2c02a8ec02ebcce484af93f96bd2ac2a407d13252db148a3a4'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('OWNERS.md','owners.py','test_owners.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
