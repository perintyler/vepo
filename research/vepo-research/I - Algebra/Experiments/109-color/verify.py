from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="52d80aa03052953125860488c6221dab38dffe9af08bb67b47b4da480c028c54"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='8d17b2447ea5f802d04b177bc0393874bdaf374f6e24fea9cc51c4ad15eec8fa'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('OPAQUE.md','opaque.py','test_opaque.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
