import pathlib as p, hashlib, datetime, sys
D=p.Path(__file__).resolve().parents[1]
A=p.Path('/Users/tyler/.vepo/slots.noindex/vepo/slot-1/research/2026-12-15-architecture-review')
files=['milestone-1/local','private-execution/local','private-execution/private','link-rebase/local','link-rebase/links','warm-pool/local','warm-pool/warm','capture-save/local','capture-save/capture','concurrency/draft']
def pin(path, dest=None):
    path=p.Path(path)
    t=path.stat(); data=path.read_bytes()
    checksum=hashlib.sha256(data).hexdigest()
    assert data==path.read_bytes() and t.st_mtime_ns==path.stat().st_mtime_ns
    if dest:
        with (D/dest).open('xb') as out: out.write(data)
    print(datetime.datetime.now(datetime.timezone.utc).isoformat(),datetime.datetime.fromtimestamp(t.st_mtime,datetime.timezone.utc).isoformat(),path,dest or '-',len(data),checksum,sep='\t')
if len(sys.argv)==1:
    print('read_utc','mtime_utc','origin','frozen','bytes','sha256',sep='\t')
    for f,n in zip(files,'M P MP L PL W LW C WC D'.split()): pin(A/(f+'.patch'),'inputs/'+n+'.patch')
else:
    for path in sys.argv[1:]: pin(path)
