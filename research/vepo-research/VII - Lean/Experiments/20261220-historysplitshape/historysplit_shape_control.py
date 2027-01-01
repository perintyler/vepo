"""Check each binary match including scaled and reversed words."""
from historyatomic_face_control import matches
from historyinterface_cap_control import profile


def run(where,build=False):
    ws=[[0]*i+[1]*(n-i) for n in range(2,11) for i in range(1,n)]
    for u in ws:
        for v in ws:
            assert matches(u,v)==(profile(v) in {profile(u),(1,1)})
    assert not matches([1,0,1,0],[1,0,1])
    print(len(ws)**2,"binary comparisons and a forbidden subword shortcut")
