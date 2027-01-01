from trial import real,scan,Path
for r,name in ((408,'base.rs'),(482,'head.rs')):
    lines = (Path(__file__).resolve().parent.parent/'cut01'/name).read_bytes().splitlines(True)
    assert len(lines)==r
    def test(data):
        return ''.join('P' if w==lines[-1] else 'F' for w in data.splitlines(True))
    blocks = [(i,test(a),test(b)) for i,(a,b) in enumerate(real())]
    row = scan(('end',blocks,r,[(1,(i*3)%7-2) for i in range(12)],8))
    x = row['optimal'][-1][-1]
    file = b''.join(pair[x>>i&1] for i,pair in enumerate(real()))
    assert file.splitlines(True)[r-1]==lines[-1]
