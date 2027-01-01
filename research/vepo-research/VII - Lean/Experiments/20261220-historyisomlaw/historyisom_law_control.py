"""Profile equality is exactly mutual matching on mixed words."""
from historyatomic_face_control import matches
from historyinterface_cap_control import profile
from historyisom_strict_control import words


def run(where,build=False):
    ws=words+[(11,14,11),(5,5,6,5,5,6),(2,1,0,1,2,0)]
    table=[[matches(u,v) for v in ws] for u in ws]
    positives=0
    for i,u in enumerate(ws):
        for j,v in enumerate(ws):
            same=table[i][j] and table[j][i]
            assert same==(profile(u)==profile(v))
            positives+=same
    assert ws[-3]!=ws[-2] and table[-3][-2] and table[-2][-3]
    print(len(ws)**2,"mixed comparisons,",positives,"mutually implying")
