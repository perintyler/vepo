from measure import *
from menus import Menu
data=json.loads((base/'relative17'/'answers.json').read_bytes())
labels={(p,m):v for p,m,v in data['labels']}
old,new,scopes,g,r,table,expand=instance(sys.argv[1])
n,r,e=source(sys.argv[1])
off=sum(1<<(i-1) for p,scope in scopes.items() if p not in data['eligible'] for i in scope)
wk=Work(max_subproblems=137,max_visits=30000000-869277)
print('fix old',off.bit_count(),'mask',off)
records=[]
for c in [1,10,100,1+sum(map(abs,g))]:
    m=menu(g,r+e,c,off=off,work=wk)
    certify(m,r+e,g,c)
    cells=paths=0
    distinct=1
    for p,scope in scopes.items():
        a,b=[sum(1<<k for k,j in enumerate(scope) if mask>>(j-1)&1) for mask in (m.low,m.high)]
        images=set()
        for x in range(1<<len(scope)):
            if a&~x or x&~b: continue
            if p in data['eligible']:
                assert labels[p,x]
                cells+=1
            else: assert x==0 and table[p,x]==old.get(p,b'')
            images.add(table[p,x])
        distinct*=len(images)
        paths+=len(images)>1
    print(c,m,'switches',m.optional.bit_count(),'paths',paths,'distinct',distinct,'checked',cells)
    assert distinct==1<<m.optional.bit_count()
    records.append([c,asdict(m)])
Path(sys.argv[2]).write_text(json.dumps(records)+'\n')
for name,f,g in frames():
    if name not in ('02file','02hunk','12file','relative'): continue
    s,x=ranked(g,f,work=wk)[0]
    for credit in (256,512,1024,4096):
        q=menu(g,f,credit,work=wk)
        a=menu(g,f,credit,anchor=x,work=wk)
        certify(q,f,g,credit)
        certify(a,f,g,credit)
        print(name,credit,q.optional.bit_count(),a.optional.bit_count(),q.reward-a.reward)
print('additional calls and visits',wk.subproblems,wk.arc_visits)
