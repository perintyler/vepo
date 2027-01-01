"""Bad histories are the same-status failures, even above a changed status."""
from historyfrontier_minimal_control import minimal
from historyfrontiertags_tags_control import code,subsets,product


def run(where,build=False):
    masks=list(map(frozenset,subsets(range(3))))
    groups=list(product(masks,repeat=2))
    xs=range(1,len(masks))
    true=frozenset(range(3))
    total=0
    # Independent optional shortcuts. Each active check detects one of them.
    for fiber in subsets(list(xs)):
        border=minimal(fiber,lambda i,j:masks[i]<=masks[j])
        for g in groups:
            for tags in [(None,None),(None,"busy"),("busy","denied")]:
                h=code(g,tags,true)
                all_ok=all(code(g,tags if i in fiber else ("other",None),true-masks[i])!=h
                           for i in xs)
                seen=all(any(tag is None and group&masks[i]
                             for group,tag in zip(g,tags,strict=True)) for i in border)
                assert all_ok==seen
                total+=1
    print(total,"status slices and operation groups")
