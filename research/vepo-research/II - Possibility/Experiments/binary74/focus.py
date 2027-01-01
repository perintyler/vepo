from actual import *
a,b=json.loads(Path('cover.json').read_text())
import inspect
src=inspect.getsource(setup).replace('for h,t in offers(i,k,max(losses)):','for h,t in offers(i,k,max(losses)):\n                    if h<required.get(i,0): continue')
exec(src)
search=setup(rows,20,81,V,w)
for h,g in [(2,2),(2,1),(1,2),(1,1),(2,0),(0,2)]:
    required={0:h,6:g}
    b=search(((0,0),(0,6),(6,6)))
    print(required,b and b[:15],w)
    if b:test([a,b])
