from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='02644b56db92d03d66014c7ef2f3fb83231bf20b4b5cba7194d5e08f8a51d77a'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='ca241dd6e7c5a576bfcee2d1a3080388b5ad278b254c2032943e18ece72ff775'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('CONSIDER.md','consider.py','test_consider.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
