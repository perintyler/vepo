"""An omitted question can separate a triple while adding no isolatable pair."""
from historyviewfiber_two_control import coordinates,pairs


def run(where,build=False):
    keys=coordinates(2)
    extra=(1,0,0,0)
    assert pairs(keys)==pairs(keys+[extra])
    assert extra[1]==extra[2]!=extra[0]
    assert not any(k[1]==k[2]!=k[0] for k in keys)
    print("Four classes of size two agree while a triple is lost")
