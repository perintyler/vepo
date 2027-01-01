"""Exercise both branches of the threshold diagnostic."""
from historyold_controls import execute
from ast import literal_eval


def diagnostic(where,t,s):
    raw="".join(execute(where,f"#eval diagnose {t} {s}"))
    if raw=="none":
        return None
    assert raw.startswith("some (")
    a,w=literal_eval(raw[5:].replace("true","True").replace("false","False"))
    assert w in s and len(set(w))>1
    return a,w


def run(where,build=False):
    wide=[0,1,2,3]
    p=[0,1]
    assert diagnostic(where,[p],[wide])==(False,wide)
    assert diagnostic(where,[[2,2]],[[4],wide])==(True,wide)
    assert diagnostic(where,[wide],[p]) is None
    assert diagnostic(where,[],[[],[1]]) is None
    print("same wide word with first failure at four or two, two safe controls")
