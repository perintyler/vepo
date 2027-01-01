from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="fb5d9937af3b09d78ebcf0d1eb079c2783e8003bb8e9448bb364625439ebf1b4"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='a4aeda336145df4c3b89222a961574f27cba1a9bd07aa41c92645964c238a377'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('TARGET.md','target.py','test_target.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
