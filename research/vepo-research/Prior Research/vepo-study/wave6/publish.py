from submit import *
tag=prefix+'product'
seed=(root/'queries.id').read_text().strip()
if not json.loads(cli('op','log','--ref',tag,'-l','1','--json')):cli('fork',seed,tag)
pin=head(tag)
ps=[p for p in sorted((base/'final').glob('*')) if p.suffix in ('.py','.md')]
batch=[]
for p in ps:
 f=path(p.name)
 if cli('ls',pin,f).strip():
    if cli('read',pin,f)==p.read_bytes():continue
    batch.append(dict(path=f,content=p.read_text()))
 else:batch.append(dict(path=f,content=p.read_text(),expected_digest='<missing>'))
if batch:
 cli('edit',tag,'--expected-delta-id',pin,'--batch','-',data=json.dumps(batch).encode())
 pin=head(tag)
for p in ps:verify(pin,p.name,p.read_bytes())
(root/'context.id').write_text(pin+'\n')
print(pin)
