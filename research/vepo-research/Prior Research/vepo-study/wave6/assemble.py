from submit import *
import shutil
for f in files('ABCD'):
    p=base/'submissions/v6a2'/f
    target=f
    data=p.read_text()
    for k,name in zip('ABCD',['focus','windows','edits','anchors']):
        if f==k+'.py':target=name+'.py'
        if f=='test_'+k+'.py':
            target='test_'+name+'.py'
            data=data.replace('from '+k+' import','from '+name+' import')
    (base/'final'/target).write_text(data)
