"""Supply independent augmented books and corruptions to the Lean replay."""
from emit_loss_control import augment, bundle, compile_loss, execute


def check(where,lo,hi,p):
    rows,tips,target=p
    upper=bundle(augment(hi,p),tips)
    lower=bundle(augment(lo,p),tips)
    src=f"def printedPacket : Packet := ⟨{rows},{tips},{target}⟩\n"
    src+=f"def upperBook : Bundle := {upper}\n"
    src+=f"def lowerBook : Bundle := {lower}\n"
    for g,b in [(hi,"upperBook"),(lo,"lowerBook"),(hi,"lowerBook"),(lo,"upperBook"),
                (hi,"upperBook.tail"),(hi,f"upperBook ++ [({tips[0]},[])]")]:
        src+=f"#eval IO.println (EmitGraph.replay {g} printedPacket ({b}))\n"
    out=execute(where,src)
    print("replay",out)
    assert out==["(some true)","(some false)"]+["none"]*4


def run(where,build=False):
    hi=[(1,0)]
    lo=[]
    p=compile_loss(where,lo,hi,[0,1])
    check(where,lo,hi,p)
