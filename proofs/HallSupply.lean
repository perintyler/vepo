import MarginalEvent
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

noncomputable def bit (p : Prop) : Int := if p then 1 else 0

def touches (is : List I) (R : I → X → Prop) (s : I → Prop) (x : X) :=
  ∃ i∈is, s i ∧ R i x

noncomputable def mass (is : List I) (s : I → Prop) (need : I → Int) :=
  add is (fun i => if s i then need i else 0)

noncomputable def supply (is : List I) (R : I → X → Prop) (s : I → Prop) (xs : List X) :=
  add xs (fun x => bit (touches is R s x))

def ok (is : List I) (R : I → X → Prop) (need : I → Int) (xs : List X) :=
  ∀ s, mass is s need≤supply is R s xs

def both (s t : I → Prop) := fun i => s i ∧ t i
def either (s t : I → Prop) := fun i => s i ∨ t i

theorem modular (is : List I) (s t : I → Prop) (need : I → Int) :
    mass is (both s t) need+mass is (either s t) need=mass is s need+mass is t need := by
  unfold mass
  rw [← addBoth,← addBoth]
  apply addExt
  intro j _
  by_cases p : s j <;> by_cases q : t j <;> simp [both,either,p,q]

theorem union (is : List I) (R : I → X → Prop) (s t : I → Prop) (x : X) :
    touches is R (either s t) x ↔ touches is R s x ∨ touches is R t x := by
  simp only [touches,either,or_and_right,and_or_left,exists_or]

theorem submodular (is : List I) (R : I → X → Prop) (s t : I → Prop) (xs : List X) :
    supply is R (both s t) xs+supply is R (either s t) xs≤
      supply is R s xs+supply is R t xs := by
  unfold supply
  rw [← addBoth,← addBoth]
  apply weaker
  intro j _
  have h : touches is R (both s t) j → touches is R s j ∧ touches is R t j := by
    rintro ⟨k,m,⟨p,q⟩,r⟩
    exact ⟨⟨k,m,p,r⟩,⟨k,m,q,r⟩⟩
  rw [union]
  unfold bit
  grind

#print axioms submodular
end Hall
end Occupancy
