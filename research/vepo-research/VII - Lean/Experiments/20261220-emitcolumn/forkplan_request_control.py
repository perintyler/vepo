"""Domain rejection and stable packet layouts, including an edgeless target."""
from ast import literal_eval
from forkplan_controls import execute
from ranked_shape_control import packet


def run(where,build=False):
    tests=[([1,3],5,[0,2,5],True),([1,1,3],5,[5],True),([1,3],5,[],False),
           ([1,3],5,[2,2],False),([1,3],5,[1,2],False),([1,1],5,[0],False),
           ([1,3],3,[2],False),([1,3],5,[6],False),([],5,[5],False)]
    src="".join(f"example : ready {ids} {b} {xs}={str(ok).lower()} := by decide +kernel\n"
                for ids,b,xs,ok in tests)
    src+="""#eval do
  for q in options [1,1,3] [5,0,2,4] do
    let p := emit (Envelope.ForkPlan.compile [1,1,3] 5 q) 15
    IO.println (p.target,p.inputs,edges p)
"""
    out=execute(where,src)
    labels=[1,1,3,5,0,2,4]
    for i,(line,c) in enumerate(zip(out,labels,strict=True)):
        target,(tips,edges)=literal_eval(line)
        a=c if i<3 else 1
        k=2 if i<3 else 3
        assert target==(1 if c==5 else c)
        assert tips==[15,18+k]
        assert edges==packet(a,4-a,15,k)
    print(len(tests),"domain checks,",len(labels),"rendered recipes")
