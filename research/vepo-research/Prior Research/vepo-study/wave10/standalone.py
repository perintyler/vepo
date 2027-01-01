import pins
from pins import *
parent='d6036f206787580a4b0f6d8548b43e1579589ecf'
name=prefix+'clean'
if not head(name):cli('new',name,'--base',parent)
pins.seed=head(name)
before=inspect(pins.seed,original)
target=write('independent',files(base/'final'))
assert target['files']==read('product')['files']
save('standalone',dict(parent=parent,before=before,**target))
(root/'selector.id').write_text(target['pin']+'\n')
print(target['pin'])
