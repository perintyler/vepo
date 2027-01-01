from native539 import *
def main():
    a=Attached(*map(read_snapshot,REFS))
    image,x,free,C=optimum(a)
    streams=dict(zip(a.atlas.paths,a.atlas.streams))
    def blocks(p):
        for g,b in streams[p]:
            r=a.atlas.rep[abs(g)] if g else 0
            if r in free:continue
            if not g or x[r]==(g>0):yield g,b
    seen={}
    stack=[p for p in image if root(p) and any(b for g,b in blocks(p))]
    for p in stack:seen[p]=None
    while stack:
        p=stack.pop()
        for g,b in blocks(p):
            for choices in targets(p,b):
                q,=set(choices)&streams.keys()
                assert q in image
                if q not in seen:
                    seen[q]=p,g
                    stack.append(q)
    print('forced',len(seen))
    q='crates/vepo-project/src/reconcile.rs'
    print('chain',q,seen[q],seen[seen[q][0]])
    assert b''.join(b for g,b in blocks(q))==image[q]
    assert all(not g or a.atlas.rep[abs(g)] not in free for g,b in streams[q])
    print('file',len(image[q]),sha256(image[q]).hexdigest())
    assert not native()('local', {q:image[q]},True)
    for g,b in streams[q][:15]:
        r=a.atlas.rep[abs(g)] if g else 0
        print(g,r,not g or x[r]==(g>0),len(b),b[:70])
if __name__=='__main__':main()
