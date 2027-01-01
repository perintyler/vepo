"""Execute the one-book compiler and independently score real edge lists."""
from emit_packet_control import pre, execute, parse, verify
from suite_batch_control import subsets, bundle
from suite_probe_control import answer


show=pre+"""def diagnosticText (lo hi : Edges) (ids : Word) (b : Bundle) :=
  match EmitGraph.build lo hi ids (readBook b) with
  | none => "invalid"
  | some none => "same"
  | some (some p) => dumpPacket p
"""


def source(lo,hi,ids):
    return f"#eval IO.println (diagnosticText {lo} {hi} {ids} {bundle(hi,ids)})\n"


def compile_loss(where,lo,hi,ids):
    src=show+source(lo,hi,ids)
    out=execute(where,src)
    print(src,out)
    rows,tips,target=parse(out[0])
    verify(rows,tips,ids)
    return rows,tips,target


def augment(g,packet):
    return g+[(i,j) for i,ps in packet[0] for j in ps]


def winner(g,packet):
    return answer(augment(g,packet),packet[1])


def run(where,build=False):
    lo=[(2,1),(1,0)]
    hi=[(2,0)]+lo
    ids=[2,0]
    p=compile_loss(where,lo,hi,ids)
    assert winner(hi,p)[1]==p[2]==0
    for g in subsets(lo):
        assert winner(g,p)[1]!=0
    # An unreachable old component can corrupt a packet based on reachable bounds alone.
    bad=[(i,99_999) for i in p[1]]
    assert bundle(hi+bad,ids)==bundle(hi,ids)
    assert winner(hi+bad,p)==(len(p[1]),99_999)
    q=compile_loss(where,lo,hi+bad,ids)
    assert min(dict(q[0]))>max(p[1])
    assert winner(hi+bad,q)[1]==0 and winner(lo,q)[1]!=0
    cases=show+source(hi,hi,ids)+source(hi,lo,ids)
    assert execute(where,cases)==["same","invalid"]
    print("four lower rejections, hidden component collision, padded recovery")
