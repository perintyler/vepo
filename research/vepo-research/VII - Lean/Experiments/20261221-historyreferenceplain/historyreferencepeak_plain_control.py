"""Check the plain formula even for colliding ID labels."""
from historyreferencepeak_controls import execute


def run(where,build=False):
    rows=execute(where,"""#eval do
  for n in [:65] do
    for F in [id, (fun x : Nat => x-x)] do
      IO.println (HistoryReference.certificate F (fun _ => none) n).length
""")
    assert list(map(int,rows))==[max(0,n-1)**2//4 for n in range(65) for _ in range(2)]
    print(len(rows),"all-none schedules, including invalid names")
