import CutBook
namespace CutModel
namespace Cached

def prepare (fs : List File) : Option (Bits × Net) :=
  (build (constraints fs)).map fun bs =>
    let s := run (state bs) Flow.probe
    (s,assemble (switched (group fs) s) (keys fs))

theorem prepareLaw (fs : List File) : prepare fs=CutModel.prepare fs := by
  rw [CutModel.prepare,← buildLaw,Option.map_map]
  rfl

def branch (fs : List File) (D : SetList) (v : Bits) :=
  force D v (witness (prepare (restrict fs D v)))

def optimize (fs : List File) (D : SetList) :=
  if (prepare (restrict fs D Flow.probe)).isSome then
    choose (price fs) ((worlds D).map (branch fs D)) else none

theorem same (fs : List File) (D : SetList) : optimize fs D=CutModel.optimize fs D := by
  have e : branch fs D=CutModel.branch fs D := by
    funext v
    rw [branch,CutModel.branch,prepareLaw]
  rw [optimize,prepareLaw,e]
  rfl

theorem optimal {fs : List File} {D : SetList} {x : Bits}
    (a : optimize fs D=some x) : Best (price fs) x :=
  optimum ((same ..).symm.trans a)

#print axioms same
#print axioms optimal
end Cached
end CutModel
