import BoxMinimum
import RewireSpare
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
namespace Fixed
variable {k : Nat}
variable {z : Nat}

namespace Jump
variable {bD : Bool} {V : Winners.Table}
variable {A C : Winners.Table}
open Planner
variable {f g : Nat → Word} {m : Nat}

open Spares

def parents (es : Arcs) (i : Nat) := (es.filter (fun c => decide (c.1=i))).map Prod.snd

theorem parentLaw (es : Arcs) : arcs (parents es)=Spares.edge es := by
  funext i j
  apply propext
  simp [arcs,parents,Spares.edge]

theorem swap (bD : Bool) : minimum [0,3] 4 bD (parents g0) (parents g7)=some 1 := by
  have e : visible [0,3]=vis := by funext i; simp [visible,vis,ends]
  have a : Box (visible [0,3]) (arcs (parents g0)) 4 := by
    rw [parentLaw,e]
    constructor
    · simp [vis,ends]
    intro i j h
    simp [Spares.edge,g0] at h
    grind
  have b : Box (visible [0,3]) (arcs (parents g7)) 4 := by
    rw [parentLaw,e]
    constructor
    · simp [vis,ends]
    intro i j h
    simp [Spares.edge,g7] at h
    grind
  apply (Jump.exact a b (by rw [parentLaw];exact fun _ => cert0.dag)
    (by rw [parentLaw];exact fun _ => cert7.dag)).mpr
  unfold Budget
  rw [parentLaw,parentLaw,e]
  constructor
  · exact transferMode (fun _ h _ => h) ((serialize closedDAG).mp (uncount schedule))
  intro k h
  cases k with
  | zero => exact False.elim (impossible (rowsOfEdges (transferMode (fun _ _ => trivial) h)))
  | succ k => omega

#print axioms swap
end Jump
end Fixed
end Geometry
end Rewire
end Envelope
