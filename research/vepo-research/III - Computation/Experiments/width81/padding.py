from pathlib import Path
exec(Path(__file__).with_name('test.py').read_text().split('def grid(')[0])
examples=[ast.literal_eval(row.split(' ',3)[3] .split("') ")[0]+"')") for row in Path(__file__).with_name('first.txt').read_text().splitlines() if row.startswith('witness identifier')]
for a,b in examples:
    for ch in (b'q',b' '):
        suffix=b.rstrip(b'\n')
        target=b[len(suffix):]
        j=suffix.find(b'\n')
        if j<0:j=len(suffix)
        def source(k):return a+(b'q'+b' '*(k-1) if ch==b'q' else b' '*(k-1)+b'q')+suffix[:j]+b' '*(180-k)+suffix[j:]+target
        ks=[1,2,3,4,5,6,7,8,9,10,32,48,64,65,66,90,94,95,96,97,98,120,140,155,170]
        rows=list(map(source,ks))
        assert len({(len(t),tuple(i for i,c in enumerate(t) if c==10)) for t in rows})==1
        results=run(rows)
        for i,(x,y) in enumerate(itertools.pairwise(results)):
            if x and y and x[0]!=y[0] and max(x[0],y[0])<len(a):
                print(a,b,ch,ks[i:i+2],x,y,'line',j)
                break
print(cost)
