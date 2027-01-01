from pathlib import Path
import json,subprocess,sys
folder=Path(__file__).resolve().parent
head="b9ef6cf7d8d498fe94fbd989735dfe4d4e57e935388a580602786e8a487c824d"
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
control='1e0ed7a467738006cabefba57924fd6d7af1ecf3035dd394eb639f356772b89f'
old=changed(control)
new=changed(head)
assert new-old=={'research/delta-algebra/'+f for f in ('LINE_ORDER.md','line_order.py','test_line_order.py','git_line_order.py')}
assert not old-new
for p in sorted(old):
    assert get(control,p)==get(head,p),p
for p in sorted(new-old):
    f=Path(p)
    assert get(head,p)==(f.read_bytes(),False)==((folder/f.name).read_bytes(),False)
    assert not f.stat().st_mode&0o111
    print('verified',p)
print(len(old),len(new),head)
