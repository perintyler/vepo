from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='ec4f1e80e7d29ca1ababdf9ebdf77c99cd8acf7d630ed9b6b813bcd0025c9195'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='40ae9a40f080c408690c94984576a5c44360c672f030b93bf6516f7f83812922'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('CROSSCOST.md','crosscost.py','test_crosscost.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
