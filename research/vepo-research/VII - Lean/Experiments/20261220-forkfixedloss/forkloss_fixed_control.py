"""Check all fixed loss tapes on two orientations and an over-budget mask."""
from itertools import product
from forkloss_controls import execute
from forkloss_early_control import expected, answer


pre="""def fixedTrial (ids : Word) (b i h e : Nat) (es : Edges) (mask : List Bool) : IO Unit := do
  let tape := send (ForkLoss.read ids es) (ForkLoss.batch ids i h e) mask
  IO.println (ForkLoss.decode ids b i h e tape)
"""


def checkFixed(value,ids,b,i,h,e,es,mask):
    words=[w for w in expected(ids,i,h) for _ in range(e+1)]
    valid=all(answer(es,w)==(len(w),i) for j,w in enumerate(words) if j>=len(mask) or not mask[j])
    assert value==str(valid).lower()
    return valid


def run(where,build=False):
    g=[(1,0),(2,0)]
    wrong=g+[(1,3),(3,2)]
    cases=[([1,2],3,0,2,2,es,list(mask))
           for es in [g,[],wrong,g+[(2,3),(3,1)]]
           for mask in product([True,False],repeat=6) if sum(mask)<=2]
    cases.append(([1,2],3,0,2,2,wrong,[True]*3))
    src=pre+"#eval do\n"+"".join(f"  fixedTrial [1,2] 3 0 2 2 {c[5]} {str(c[6]).lower()}\n"
                                  for c in cases)
    out=execute(where,src)
    for j,(x,c) in enumerate(zip(out,cases,strict=True)):
        assert checkFixed(x,*c)==(c[5]==g or j==len(cases)-1)
    print("88 fixed tapes, erasing all three disagreements beyond budget hides an actual mismatch")
