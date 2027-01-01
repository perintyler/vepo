import RewireBridge
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Planner
open Duel.Data
variable {ids : Word} {f g : Nat → Word} {T U : Winners.Table}

def plan (q : Guarded.Query) (ids : Word) (B : Nat) (f g : Nat → Word) :=
  Edits.plan q ids (List.range B) (table B f) (table B g)

def connectedEdges (ids : Word) (B : Nat) (f g : Nat → Word) :=
  Toggles (visible ids) (B*B) (fun H => DAG (arcs f) ∧ DAG (arcs g) → DAG H)
    (arcs f) (arcs g)

theorem law {q : Guarded.Query} (c : Guarded.Correct q)
    (h : Box (visible ids) (arcs f) B) (k : Box (visible ids) (arcs g) B) :
    (plan q ids B f g).isSome=true ↔ connectedEdges ids B f g := by
  unfold plan connectedEdges
  rw [edgeLaw h k,← bridge h k,Option.isSome_iff_exists]
  simp only [Edits.planLaw c]
  exact ⟨fun ⟨_,w,_⟩ => w,fun w => ⟨_,w,rfl⟩⟩

def check (ids : Word) (B : Nat) (f g : Nat → Word) :=
  (plan Guarded.localQuery ids B f g).isSome

theorem verified (h : Box (visible ids) (arcs f) B) (k : Box (visible ids) (arcs g) B) :
    check ids B f g=true ↔ connectedEdges ids B f g := law Guarded.verified h k

#print axioms verified
end Planner
end Rewire
end Envelope
