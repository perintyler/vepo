from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='d7d75f6735c8eb02b4589033218a0b6cd7998b21ba9f93cc02db36d23d81076b'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='c5405401915eb18027bf6f2aea8631b0eeaf6bfd25f0a0b678432743e7aec246'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('PERSISTENT.md','persistent.py','test_persistent.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
