import RewirePlanner
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Planner
open Duel.Data
variable {ids : Word} {f g : Nat → Word} {T U : Winners.Table}

def Realizes (ids : Word) (B : Nat) (E : Graph) (T : Winners.Table) :=
  ∀ i, i∈ids → ∀ j, j<B → ∀ n, T i j=some n ↔ Near E i j n

theorem realizes (h : Box (visible ids) (arcs f) B) :
    Realizes ids B (arcs f) (table B f) :=
  fun i p _ _ _ => tableLaw h (h.1 i p)

namespace Triangle

def left (i : Nat) : Word := if i=0 then [2] else if i=1 then [0] else []
def right (i : Nat) : Word := if i=1 then [0] else []

theorem boxes : Box (visible [0,1]) (arcs left) 3 ∧ Box (visible [0,1]) (arcs right) 3 := by
  have t : ∀ x, visible [0,1] x → x<3 := by simp [visible]
  refine ⟨⟨t,?_⟩,⟨t,?_⟩⟩ <;> intro x j r <;>
    simp only [arcs,left,right] at r <;> split at r <;> simp_all <;> grind

theorem result :
    plan Guarded.localQuery [0,1] 3 left right = some [(1,2),(0,2)] := by decide +kernel

def mid := Edits.patch (table 3 left) (table 3 right) [(1,2)]

theorem bad : ¬∃ E, Realizes [0,1] 3 E mid := by
  rintro ⟨E,r⟩
  have a := (r 1 (by decide) 0 (by decide) 1).mp (by decide)
  have b := (r 0 (by decide) 2 (by decide) 1).mp (by decide)
  obtain ⟨k,g⟩ := nearest (append a.1 b.1)
  have : mid 1 2=none := by decide
  have t := (r 1 (by decide) 2 (by decide) k).mpr g
  simp [this] at t

theorem exampleLaw :
    connectedEdges [0,1] 3 left right ∧
    Edits.Same [0,1] (List.range 3) (table 3 left) mid ∧
    ¬∃ E, Realizes [0,1] 3 E mid := by
  refine ⟨(verified boxes.1 boxes.2).mp ?_,?_,bad⟩
  · unfold check
    rw [result]
    rfl
  exact (Edits.correct Guarded.verified result).2.2.2.1 1

#print axioms result
#print axioms exampleLaw
end Triangle
end Planner
end Rewire
end Envelope
