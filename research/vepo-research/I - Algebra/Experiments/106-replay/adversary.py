from replay import Replay,farthest
for c in range(9):
    n=2*c+1
    r=[0]*n; s=[False]*c+[True]*(c+1)
    H=[(j,) for j in range(n)]
    game=Replay(r,H,s)
    assert game.start()==()
    trace=[]
    for t in range(450):
        i=next(i for i in range(c,n) if game._game._status[i] is True)
        trace.append((i,))
        game.step((i,))
    offline=sum(map(len,farthest(r,H,s,trace)))
    assert game.work['inspections']>=450-c
    assert game.work['inspections']<=(c+1)*offline
    print(c,game.work,offline)
