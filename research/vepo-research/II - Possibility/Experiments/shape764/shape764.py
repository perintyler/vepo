from deep764 import *
def shape(c):
    top=c.index(max(c))
    up=all(a<=b for a,b in zip(c[:top],c[1:top+1]))
    down=all(a>=b for a,b in zip(c[top:],c[top+1:]))
    fails=sum(b*b<a*d for a,b,d in zip(c,c[1:],c[2:]))
    return c.count(0),int(not (up and down)),fails
def divide(c):
    total=nonneg=work=0
    res=c
    while len(c)>1:
        work+=len(c)
        assert work<=2000000
        q=[c[0]]
        for x in c[1:-1]:q.append(x-q[-1])
        if q[-1]!=c[-1]:break
        assert max(abs(t).bit_length() for t in q)<=8192
        total+=1
        if min(q)>=0:
            nonneg+=1
            assert nonneg==total
            res=q
        c=q
    return total,nonneg,res,work
def get(key):
    root=Path(__file__).parent
    answers=[]
    for folder in [root,root.parent/'spectrum763']:
        for line in (folder/'scope.log').read_text().splitlines():
            if line.startswith('ok '+str(key)+' [] [] '):
                d=int(line.split('[] [] ')[1].split()[0])
                v=ast.literal_eval(line.split('} ',1)[1])
                if type(v)==dict:v=[v.get(i,0) for i in range(d,max(v)+1)]
                answers.append((d,v))
    assert all(x==answers[0] for x in answers)
    return answers[0] if answers else None
if __name__=='__main__':
    for key,args in cases():
        v=get(key)
        if v is None:continue
        d,c=v
        a=Reform(args)
        linked={abs(i) for row in a.rows for i in row}
        free=sum(abs(a.cost[i]-a.cost[-i])==1 for i in a.visible-linked)
        absolute,n,res,work=divide(c)
        assert free<=n
        print(key,'|',d,len(c)-1,*shape(c),free,n,absolute,*shape(res),work)

