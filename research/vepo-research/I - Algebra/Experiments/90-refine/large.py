from refine import refine,normal,join,Transport
d=1<<500
p=[(i,d,d+1) if i%2 else (d,) for i in range(150)]
q=[(i,d,d) if i%2==0 else g for i,g in enumerate(p)]
r=[(i,d,0) if i%2==0 else g for i,g in enumerate(p)]
t=refine(p,q)
assert isinstance(t,Transport) and t.output_size==300*d+75
assert join(p,q)==tuple(q)
assert join(q,r) is None
print('stages',len(p),'spans',len(t.pieces),'source',t.size,'target',t.output_size)
