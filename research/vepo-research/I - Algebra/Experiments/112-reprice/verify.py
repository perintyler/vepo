from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="1f42c45ce9b2858e5703e81d969adc70d87afc186a35b652363107cd09f953a2"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='e4a91cd040cbdbe121d2691b9c84b0b7668cddc0d33ca6e55bd3271b798a48b5'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('REPRICE.md','reprice.py','test_reprice.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
