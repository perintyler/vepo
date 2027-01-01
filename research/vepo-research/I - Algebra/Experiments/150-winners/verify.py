from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='100af3655c386483d7e86e16f70c8bb6a3e8b5db7f6ff4f325433d4d9a08880c'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='6c32cc433359ce67c8eb5ec0f9e6ecf8a2a36a4e915d16bcb16fdb2ecb54cd38'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('WINNERS.md','test_winners.py','winners.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
