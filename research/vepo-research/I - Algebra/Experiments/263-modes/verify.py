from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='9180a1e4871feabe7e1237c9889bb15ad290a7872b9006cc8a4f88aa6dc26019'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='6b23c93905aa283340d3e75b5b15d43bd176cdb767b70ee21e55d632cfbeaf90'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('MODES.md','modes.py','test_modes.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
