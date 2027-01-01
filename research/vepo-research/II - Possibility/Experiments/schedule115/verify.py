from mincut import *
for tag in tags:
    f=Chain(tag)
    path,score=json.loads(Path(__file__).with_name(tag+'.json').read_bytes())
    B=reduce(and_,[b for b in f.new if b.bit_count()>=10])
    if tag in ['021','513']:
        i,j=(108,1) if tag=='021' else (53,9)
        path=f.span((B^digit(i))|digit(j))
        score=f.costs(path)
    assert f.costs(path)==score
    k=score.index(max(score))
    assert f.concrete(path[k])==score[k]
    print(tag,k,max(score),f.w,f.d.visits)
    Path(sys.argv[1],tag+'best.json').write_text(json.dumps((path,score)))
