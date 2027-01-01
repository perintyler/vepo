from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='662a1ad1f70a3310ab8d4be0c97eff3f4b44e00c29b992f7f5e388bcc9d0d4f8'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='92b91098fb995e656459daa3ecf38f125c5922b1b83e4ca9564f8be4a1f5bc84'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('PROPAGATION.md','propagation.py','test_propagation.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
