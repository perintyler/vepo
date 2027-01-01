import DeficitSharp
namespace Shared
namespace Schedule
namespace Repair
open Profiles.Linear Deficit
open scoped Classical
variable {X S : Type} {fs gs : List (Feature X)} {p q t : X → Prop} {x : X} {xs : List X} {k : Nat}

def forces (fs : List (Feature X)) (p q : X → Prop) :=
  ∀ f, Span fs f → (∀ x, p x → f x=0) → ∀ x, q x → f x=0

theorem rows (u : ∀ x, p x → q x) (fs : List (Feature X)) :
    onRows p fs≤onRows q fs ∧ (onRows p fs=onRows q fs ↔ forces fs p q) := by
  let i := fun x : Subtype p => (⟨x.val,u _ x.property⟩ : Subtype q)
  let j := fun x : Subtype q => x.val
  have e : imageCols (fun z : Subtype p => z.val) fs=imageCols i (imageCols j fs) := by
    simp only [imageCols,List.map_map];rfl
  unfold onRows
  rw [e]
  refine ⟨neverMore _ _,(imageRank _ _).trans ?_⟩
  constructor
  · intro d f m a x v
    exact d _ (alongSpan j m) (fun z => a _ z.property) ⟨x,v⟩
  intro d f m a z
  obtain ⟨g,l,rfl⟩ := liftAlong m
  exact d _ l (fun x v => a ⟨x,v⟩) _ z.property

#print axioms rows
end Repair
end Schedule
end Shared
