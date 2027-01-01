"""The Lean list may use scaled representatives. Compare primitive profiles."""
from ast import literal_eval
from historykcost_profile_control import required,profile
from historycounts_controls import execute


def run(where,build=False):
    lines=execute(where,"""#eval do
  for k in List.range 10 do
    for d in List.range 10 do IO.println (tests k d)""")
    assert len(lines)==100
    total=0
    for index,line in enumerate(lines):
        k,d=divmod(index,10)
        ws=literal_eval(line)
        assert {profile(w) for w in ws}==required(k,d)
        assert len(ws)==len(required(k,d))
        assert all(len(w)<=d and len(set(w))==min(k,d) for w in ws)
        total+=len(ws)
    print("100 lists,",total,"retained tests with independent profile equality")
