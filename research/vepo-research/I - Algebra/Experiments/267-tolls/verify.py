from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='54b1154587c3cd82ae0cb9dd6d8dcb16f92782c9f0276d43269f859edd3241ab'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='ec4f1e80e7d29ca1ababdf9ebdf77c99cd8acf7d630ed9b6b813bcd0025c9195'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('TOLLS.md','test_tolls.py','tolls.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
