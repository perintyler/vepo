from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='177a2f65db0bbe502ec1e6c16cdc4b388931f731b57b3c1d28b6d87fd03fda2a'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='2d971d123d4e8495de230d9528315139404d73419ef394dc0ddf1d2afdb4fed8'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('DISCLOSE.md','disclose.py','test_disclose.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
