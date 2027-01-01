from pathlib import Path
import hashlib
def grab(name,h):
    s=(Path(__file__).parent.parent/name/'test.py').read_bytes()
    assert hashlib.sha256(s).hexdigest()==h
    return s.decode()
exec(grab('tile96','3f5b8af27893939c019bdc99001619bd87501423bfe884a0fbb6f5896c51d6da').split('total=Counter()')[0])
previous91=grab('emit91','2172509637af9c61f45996942df394cb9e5c4bfdf968123e5e1e6f1114ed50d1')
exec(previous91[previous91.index('def indexed('):previous91.index('\nstats=defaultdict')].replace('1000000','1024'))
def cross(n,region,L,H,R,index,basis,m):
    p=len(R)
    m['gap']+=H-L
    if p>W:return None
    m['demands']+=1
    t=index[0]
    cache=Tiles(t,32,138)
    index[0],good=tiled(cache,t,L,H,p)
    if not good:return None
    j,head=after(t,L,H,p)
    if not head.startswith(R) and not R.startswith(head):return None
    if j==H:return (R+head)[-p:]
    back=b''
    while len(back)<p:
        j=max(L,H-W)
        assert j<H
        back=spanemit(t,j,H)+back
        H=j
    return back[-p:]
def apply(s,E):
    out=[]
    i=0
    for a,b,v in E:
        if not 0<=i<=a<=b<=len(s):return
        out.extend((s[i:a],v))
        i=b
    return b''.join((*out,s[i:]))

