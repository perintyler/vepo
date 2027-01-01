from actual import *
a,b=json.loads(Path('cover.json').read_text())
import inspect
src=inspect.getsource(setup).replace('for h,t in offers(i,k,max(losses)):','for h,t in offers(i,k,max(losses)):\n                    if h<required.get(i,0): continue')
exec(src)
search=setup(rows,20,81,V,w)
required={0:2,6:2}
b=search(((0,0),(0,6),(6,6)))
print(b,w)
Path('b.json').write_text(json.dumps(b))
