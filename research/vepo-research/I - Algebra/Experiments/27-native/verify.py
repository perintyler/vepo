from pathlib import Path
import json,subprocess
folder=Path(__file__).resolve().parent
info=json.loads((folder/'edit.json').read_text())
head=info['delta_id']
control=info['parent_delta_id']
assert json.loads((folder/'sync.json').read_text())['delta_id']==head
def changed(v):
    output=subprocess.check_output(['vepo','diff',v,'--stat'],text=True)
    return {line.split(' | ')[0].strip() for line in output.splitlines() if ' | ' in line}
def get(v,p):
    obj=json.loads(subprocess.check_output(['vepo','read',v,p,'--json']))
    assert obj['delta_id']==v
    return obj['content'].encode(),obj['executable']
paths=changed(head)
assert paths==changed(control)
target='crates/vepo-core/src/store/ancestry.rs'
assert target in paths
for p in sorted(paths):
    if p==target:
        assert get(control,p)==((folder/'original.rs').read_bytes(),False)
        assert get(head,p)==((folder/'ancestry.rs').read_bytes(),False)==(Path(p).read_bytes(),False)
        assert not Path(p).stat().st_mode&0o111
    else:
        assert get(head,p)==get(control,p),p
print(head,len(paths),'paths checked - only',target,'changed')
