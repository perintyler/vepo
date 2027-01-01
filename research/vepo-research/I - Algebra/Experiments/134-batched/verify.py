from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="586fff440d05015bbb5bd2b9dc7e30e1e0226b1996d60ef409d00d69d3e3f266"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='035b936a17371672325387aebae47ad27cf994c2d24835f5d0b0a0f502e0e095'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('BATCHED.md','batched.py','test_batched.py')}
assert not old-new
for p in sorted(old-{'research/delta-algebra/probes.py'}):
    assert get(control,p)==get(head,p),p
for p in sorted((new-old)|{'research/delta-algebra/probes.py'}):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old)-1,len(new),head)
