from boundary760 import *
for key,args in cases():
    if key not in [((8,0),0),((8,0),8)]:continue
    lines=Path(__file__).with_name('scope.log').read_text().splitlines()
    line=next(s for s in lines if s.startswith('ok '+str(key)+' '))
    prior=ast.literal_eval(line[line.rindex('('):])
    ix=Reform(args)
    j=sorted(ix.channels)[len(ix.channels)//2]
    x=solve(key,args,{j})
    y=solve(key,args,set(),{j})
    if 'unknown' not in (x,y):
        assert x and y and combine(x,y,False)==prior
        print('match',key,j,len(str(prior[0])),prior[1]/prior[0],x[2:],y[2:])

