from bind import *
name=prefix+'queries'
seed=(root/'spacecalc.id').read_text().strip()
if not head(name):cli('fork',seed,name)
pin=head(name)
for p in sorted((base/'product').glob('*')):
 if p.suffix not in ['.py','.md']:continue
 f='research/spacecalc/'+p.name
 if not cli('ls',pin,f).strip() or cli('read',pin,f)!=p.read_bytes():
  cli('edit',name,f,'--expected-delta-id',pin,'--stdin',data=p.read_bytes())
  pin=head(name)
 assert cli('read',pin,f)==p.read_bytes()
print(pin)
(root/'queries.id').write_text(pin+'\n')
