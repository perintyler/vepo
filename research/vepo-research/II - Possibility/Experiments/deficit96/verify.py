from moment import *
y,A,B,S,fixed=json.loads((Path(sys.argv[1])/'certificate.json').read_bytes())
g,rows,n=inputs(base/'moment88','021')
visits=0
def check(root,b,known,upper):
    global visits
    active={root}
    out=0
    done=set()
    while active:
        u=active.pop()
        done.add(u)
        out|=rows[u][1]
        for v,l in g[u]:
            visits+=1
            if visits>500000:raise OverflowError
            if v in done:continue
            possible=True
            if l:
                digit=1<<(abs(l)-1)
                possible=bool(digit&b)==(l>0) if known&digit else upper
            if possible:active.add(v)
    return out
assert fixed&~S==0 and S.bit_count()==118 and fixed.bit_count()==36
assert rows[1384][0]=='main' and rows[2206][0]=='run_cached_build'
s=1<<132
u=1<<103
v=1<<120
assert not (s|u|v)&S
assert (check(1384,y,fixed,True)&~S).bit_count()<=2
for flag in [0,1]:
    req=S|s|u|(v if flag else 0)
    assert not req&~check(2206,(y&~s)|(flag*s),fixed|s,False)
print('verified',visits,2<<(S.bit_count()-fixed.bit_count()))
