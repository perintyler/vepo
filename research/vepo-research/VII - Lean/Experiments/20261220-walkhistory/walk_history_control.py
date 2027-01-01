"""Check rejection, reach mismatch, cost mismatch and proved equivalence."""
from walk_choice_control import bundle
from walk_controls import execute


def run(where,build=False):
    one=[(1,0)]
    two=[(1,2),(2,0)]
    cases=[(one,one,[0,1],"same"),
           (one,[],[0,1],"reach"),
           (one,two,[0,1],"cost"),
           ([],[(8,9)],[0,1],"same"),
           (one,two,[1],"same"),
           (one,one,[0,1],"reject")]
    source="""def tag : Option (Option Duel.Counter) → String
  | none => "reject"
  | some none => "same"
  | some (some (.reach _ _)) => "reach"
  | some (some _) => "cost"
"""
    for es,gs,w,expected in cases:
        a,b=bundle(es,w),bundle(gs,w)
        if expected=="reject":
            b=b[:-1]
        source+=f"#eval IO.println (tag (decideHistory {w} {es} {gs} (readBook {a}) (readBook {b})))\n"
    result=execute(where,source)
    assert result==[c[-1] for c in cases],result
    print("diagnostic",result)
