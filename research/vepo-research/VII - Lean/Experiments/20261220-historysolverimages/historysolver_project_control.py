"""Compare raw projected images as sets of words on the chosen carrier."""
from ast import literal_eval
from historysolver_controls import execute
from historycover_law_control import faces,images
from historyinterface_cap_control import profile,project


def run(where,build=False):
    words=[[0],[7,7],[0,1],[5,5,3,42],[2,9,1,4]]
    code=f"""def ws : List Word := {words}
#eval do
  for k in List.range 4 do
    for w in ws do IO.println (project k [w])"""
    rows=execute(where,code)
    assert len(rows)==20
    for i,row in enumerate(rows):
        k,j=divmod(i,len(words))
        w=words[j]
        expected={v for u in faces(w) for v in images(u,range(min(k,len(set(u)))))
                  if len(set(v))>=2}
        assert set(map(tuple,literal_eval(row)))==expected
        assert {profile(v) for v in expected}==project([w],k)
    assert (1,1,1) in project([[4,5,9]],3)-project([[4,5,9]],2)
    print("20 exact image sets and a lost width-three requirement at cap two")
