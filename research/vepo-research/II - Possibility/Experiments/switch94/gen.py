from pathlib import Path
s=Path('switch.py').read_text()
start=s.index('    q=deque')
end=s.index('    return col',start)
s=s[:start]+'''    total=col.copy()
    for i in range(5):
        nxt=[0]*len(g)
        for u,y in enumerate(col):
            if not y:continue
            for v,x in parents[u]:
                d.visits+=1
                if d.visits>8000000:raise OverflowError
                nxt[v]=d.op(nxt[v],d.op(y,x,False),True)
        col=nxt
        total=[d.op(a,b,True) for a,b in zip(total,nxt)]
    bound=0
    for y in col:bound=d.op(bound,y,True)
    col=[d.op(y,bound,True) for y in total]
'''+s[end:]
Path('suffix.py').write_text(s.replace("'actual'","'upper'"))
