from submit import *
name=prefix+'maintenance'
seed='66eb47924d28bc040963091a3e0fc7fe2c41c7bde5c25d818c6508739d22ec0a'
if not head(name):cli('fork',seed,name)
pin=head(name)
for p in sorted((base/'final').glob('*.py')):
    f='scripts/'+p.name
    assert cli('read',seed,f)==(base/'base'/p.name).read_bytes()
    if cli('read',pin,f)!=p.read_bytes():
        cli('edit',name,f,'--expected-delta-id',pin,'--stdin',data=p.read_bytes())
        pin=head(name)
    verify(pin,p.name,p.read_bytes())
print(pin)
(root/'maintenance.id').write_text(pin+'\n')
