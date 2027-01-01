from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="214bdb3bd2492c10e678eba251a448ec80fcb342ee45fe585f7be5e3066c8873"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='40a39b530e1d80c6b6a19e6fc2ba52dd300d7c1735b380a9c2ab752654264cf1'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('SUITE.md','suite.py','test_suite.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
