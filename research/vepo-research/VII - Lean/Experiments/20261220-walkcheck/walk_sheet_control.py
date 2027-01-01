"""Kernel-check accepted and rejected sparse distance lists."""
from walk_controls import execute


def run(where,build=False):
    lines=[]
    for i,(es,d,ok) in enumerate([
            ([],[(0,0)],True),
            ([],[],False),
            ([(0,1)],[(0,0)],False),
            ([],[(0,0),(2,0)],False),
            ([(0,1),(0,1),(1,0),(0,0)],[(1,1),(0,0),(1,1)],True),
            ([(0,1)],[(0,0),(1,1),(1,2)],False),
            ([(0,1)],[(0,0),(1,2),(1,1)],False),
            ([(0,1),(1,2),(0,2)],[(0,0),(1,1),(2,2)],False),
            ([(0,1),(1,2),(0,2)],[(0,0),(1,1),(2,1)],True),
            ([(9,8),(8,9)],[(0,0)],True),
            ([(9,8),(8,9)],[(0,0),(8,1),(9,1)],False),
            ([(0,9999999)],[(0,0),(9999999,1)],True)]):
        lines.append(f"theorem test{i} : check {es} 0 {d} = {str(ok).lower()} := by decide +kernel")
        lines.append(f"#print axioms test{i}")
    result=execute(where,"\n".join(lines))
    assert len(result)==12 and all("does not depend on any axioms" in s for s in result),result
    print(len(result),"kernel decisions without axioms")
