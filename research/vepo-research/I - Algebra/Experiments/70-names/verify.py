from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="bfe711eaf8066e6114f832da6248780a459b658482cbae59d2e5f3f71bc45963"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='1da6923eb1d101038e8e05bab188e9b770059c0b2ee7457f85763548062f2ee1'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('BRANCH_MAP.md','branch_map.py','test_branch_map.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
