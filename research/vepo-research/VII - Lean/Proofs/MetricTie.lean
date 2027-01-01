import MetricCheck
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
open Edits
variable {V A C : Winners.Table} {k : Nat} {ds : List Cell}
namespace Width
variable {m r : Nat}
open Atomic
variable {ts : Word}

namespace Tie

def baseline : Winners.Table := fun x j =>
  if x=j then some 0 else if j=1 then some 1 else none
def extra : Winners.Table := fun x j =>
  if j=0 then some (if x=2 then 2 else 1) else baseline x j

theorem sharp : Metric [2,3] 4 baseline ∧ Metric [2,3] 4 extra ∧
    SearchWidth.top [2,3] (List.range 4) baseline=1 ∧
    Edits.Same [2,3] (List.range 4) baseline extra ∧
    ¬Edits.Same [2,3] (List.range 4) baseline (Capping.cap 1 extra) := by
  rw [← validLaw,← validLaw]
  unfold Edits.Same
  rw [← Guarded.localLaw,← Guarded.localLaw]
  decide +kernel

#print axioms sharp
end Tie
end Width
end Geometry
end Rewire
end Envelope
