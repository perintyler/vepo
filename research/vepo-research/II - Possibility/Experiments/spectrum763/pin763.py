from spectrum763 import *
def check(key,args):
    a=Reform(args)
    j=sorted(a.channels)[len(a.channels)//2]
    x=query(key,args,{j})
    y=query(key,args,set(),{j})
    if 'unknown' in (x,y):return
    u=Counter(x)+Counter(y)
    prior=next((s for s in Path(__file__).with_name('scope.log').read_text().splitlines() if s.startswith('ok '+str(key)+' ')),None)
    if prior:
        d=int(prior.split('[] [] ')[1].split()[0])
        v=ast.literal_eval(prior.split('} ',1)[1])
        assert u==({d+i:f for i,f in enumerate(v)} if type(v)==list else v)
    lines=(Path(__file__).parent.parent/'delay761/scope.log').read_text().splitlines()
    v=next(s for s in lines if s.startswith('ok '+str(key)+' 2 '))
    assert stats(u)==ast.literal_eval(v[v.rindex('('):])
    print('match',key,j,len(u),bool(prior))
if __name__=='__main__':
    for key,args in cases():
        if key in ['double',((16,0),5)]:check(key,args)
