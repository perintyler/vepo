from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='378ea0635c2d63c9ead2376b70277faa7b0c1a61a493dc353b110186b48fbd71'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='695e37941e70fb35e4efc2f2af577a045de52f6f1fa8e8ba931ab5440228447e'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('HANDOFF.md','handoff.py','test_handoff.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
