from separator759 import *
for key,args in cases():
    if key not in ['double',((16,0),5)]:continue
    gc.collect()
    a=Reform(args)
    seq,w=plan(a,"centroid")
    z=Replan(seq)
    b=z.prepare(a,seq)
    stack=[n for bucket in b for n,d in bucket]
    roots=len(stack)
    seen=set()
    while stack:
        n=stack.pop()
        if n<2 or n in seen:continue
        seen.add(n)
        _,l,h=z.nodes[n]
        stack.extend((l[0],h[0]))
    print(key,roots,len(seen),dict(z.w))
