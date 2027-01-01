from delay761 import *
lines=Path(__file__).with_name('scope.log').read_text().splitlines()
for key,args in cases():
    good=[s for s in lines if s.startswith('ok '+str(key)+' ')]
    if not good:continue
    values={ast.literal_eval(s[s.rindex('('):]) for s in good}
    assert len(values)==1
    if key not in [((8,0),j) for j in (1,2,3)]+[((16,0),5)]:continue
    prior=values.pop()
    delay=int(good[0].split('ok '+str(key)+' ')[1].split()[0])
    ix=Reform(args)
    j=sorted(ix.channels)[len(ix.channels)//2]
    x=solve(key,args,delay,{j})
    y=solve(key,args,delay,set(),{j})
    if 'unknown' not in (x,y):
        assert x and y and combine(x,y,False)==prior
        print('match',key,j,len(str(prior[0])),prior[1]/prior[0],x[2:],y[2:])
