import MetricGapSize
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
namespace Gap
variable {u : Bool}

theorem corresponds (m u) :
    Agree (starts m) (List.range (m+1)) (Planner.table (m+1) (parents m u)) (costs m u) := by
  rintro ⟨i,j⟩ ⟨p,q⟩
  have v (d : Nat) := (Planner.realizes (box m u) _ p _ (List.mem_range.mp q) d).trans
    (realization m u _ p _ (List.mem_range.mp q) d).symm
  change Planner.table _ _ i j=costs _ _ i j
  cases e : Planner.table (m+1) (parents m u) i j with
  | some d => exact ((v d).mp e).symm
  | none =>
    cases t : costs m u i j with
    | none => rfl
    | some d => exact e.symm.trans ((v d).mpr t)

theorem toggles (a : 0<m) :
    Toggles (visible (starts m)) (m+1) (fun _ => True) (graph m true) (graph m false) := by
  have h := (Planner.sameLaw (box m false) (box m true)).mp
    (Edits.trans (sameAgree (corresponds m false))
      (Edits.trans (Edits.symm (pair a).1) (Edits.symm (sameAgree (corresponds m true)))))
  have s : Sub (graph m false) (graph m true) := by
    intro x y t
    obtain ⟨v,p⟩ := arc.mp t
    exact arc.mpr ⟨v,Nat.lt_succ_of_lt p⟩
  apply Toggles.back
  apply (serialize (fun _ _ _ _ _ _ _ _ => trivial)).mp
  exact sweep s (box m true) (fun _ u v => ⟨trivial,between u v h⟩)

theorem separation (a : 0<m) :
    (∃ es, Walk (starts m) (List.range (m+1)) (costs m true) (costs m false) es) ∧
    Toggles (visible (starts m)) (m+1) (fun _ => True) (graph m true) (graph m false) ∧
    ∀ k, Road (starts m) (m+1) k (costs m true) (costs m false) ↔ m≤k :=
  ⟨free a,toggles a,fun _ => sharp a⟩

#print axioms separation
end Gap
end Width
end Geometry
end Rewire
end Envelope
