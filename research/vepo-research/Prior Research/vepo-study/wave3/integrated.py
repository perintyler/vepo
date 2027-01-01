"""Read the actual virtual integration bytes and modes into a receipt."""
from teams import *
rows=json.loads((base/'batch.json').read_bytes())
receipts={}
for spec in rows:
    k=spec['tag']
    if k not in teams and k not in names:continue
    pin=spec['deltas'][0]
    receipts[k]=dict(pin=pin,files={})
    for f in spec['paths'][5:]:
        item=json.loads(cli('read',pin,f,'--json'))
        assert not item['executable']
        raw=item['content'].encode()
        receipts[k]['files'][Path(f).name]=dict(sha=hashlib.sha256(raw).hexdigest(),bytes=len(raw),executable=item['executable'])
save('receipts.json',receipts)
