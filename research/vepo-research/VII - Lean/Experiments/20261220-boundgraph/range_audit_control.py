"""Exercise one-book outcomes independently against the two-book diagnostic."""
from range_controls import execute
from range_sheet_control import families
from walk_choice_control import bundle


def term(lo,hi,ids,book=None):
    f=bundle(hi,ids) if book is None else book
    return f"oneBook {lo} {hi} {ids} (readBook {f})"


def run(where,build=False):
    src="""def compareTag (lo hi : Edges) (ids : Word) (g f : Bundle) : String :=
  let one := oneBook lo hi ids (readBook f)
  let two := decideHistory ids lo hi (readBook g) (readBook f)
  if one == two.map (·.isNone) then toString one else "mismatch"
"""
    cases=[(lo,hi,[1,2]) for lo,hi,_ in families([(1,0),(2,0),(2,1)])]
    lo=[(4,2),(2,0),(5,3),(3,0)]
    hi=lo+[(4,1),(5,1),(4,0),(5,0)]
    cases.extend([(lo,hi,[4,5]),(hi[:-4]+hi[-2:],hi,[4,5]),
                  ([(1,0)],[(1,0),(0,1)],[0,1]),([],[],[])])
    for lo,hi,ids in cases:
        src+=f"#eval IO.println (compareTag {lo} {hi} {ids} {bundle(lo,ids)} {bundle(hi,ids)})\n"
    src+=f"#eval IO.println ({term([(1,0)],[],[1])})\n"
    src+=f"#eval IO.println ({term([],[(1,0)],[1],[])})\n"
    out=execute(where,src)
    print("observed",out)
    assert "mismatch" not in out and len(out)==len(cases)+2
    assert out[-6:]==["(some false)","(some true)","(some false)","(some true)","none","none"]
    print(len(cases),"comparisons and two rejected inputs")
