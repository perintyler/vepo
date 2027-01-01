from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='ca241dd6e7c5a576bfcee2d1a3080388b5ad278b254c2032943e18ece72ff775'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='191941ff9295d88d3dfd3650137116478ab1af31b3eeec679df410d30789522a'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('ANTICHAIN.md','antichain.py','test_antichain.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
