from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head='3f306248cd831bc709cf4b9b3b86b90ae748f9a4d3dfc21d2cbb26392356b971'
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='9180a1e4871feabe7e1237c9889bb15ad290a7872b9006cc8a4f88aa6dc26019'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('PORTFOLIO.md','portfolio.py','test_portfolio.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
