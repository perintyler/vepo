from bind import *
from random import Random
ids=list(names)
Random(4567).shuffle(ids)
key={}
for j,k in enumerate(ids):
    a,width,letters=names[k]
    code=base/'code'/k
    folder=base/'scored'/k
    folder.mkdir(parents=True,exist_ok=True)
    alias='r'+str(j)
    rev=base/'review'/alias
    rev.mkdir(exist_ok=True)
    key[alias]=k
    for p in code.glob('*.py'):
        assert p.stem in [*letters,'helper']
        assert p.stat().st_size<=5000
        (rev/p.name).write_bytes(p.read_bytes())
        dest='helper_'+k if p.stem=='helper' else p.stem
        (folder/(dest+'.py')).write_bytes(p.read_bytes().replace(b'from helper import',('from helper_'+k+' import').encode()))
save('key.json',key)
