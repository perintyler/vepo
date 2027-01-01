from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="8094fa25134ae959b0da54e7471d14b5541ed5af4f57ee6c1e440bea53a47ee0"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='e268bcc0a3077f2eddaa5a22641b1c256c0c2035f121a973c2768dc2f557fb91'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('ZONES.md','zones.py','test_zones.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
