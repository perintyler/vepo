"""Check the strict hierarchy with evaluated Lean words."""
from historywidth_controls import execute
from historyatomic_face_control import matches


def run(where,build=False):
    src="""#eval (List.range 13).map fun n => width (List.range n)
#eval (List.range 13).map fun n => width (skew n)
"""
    assert execute(where,src)==[str(list(range(13))),str([2]*13)]
    for i in range(2,6):
        for j in range(2,6):
            assert matches(list(range(i)),list(range(j)))==(i>=j)
    print("16 strict-order checks, skew widths remain at two")
