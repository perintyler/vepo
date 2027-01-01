import PairwiseSubmod
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

def required (vs : List Nat) (f : Energy) : Signs :=
  fun i j b => i∈vs ∧ j∈vs ∧ ∃ x, mixed f i j x≠0 ∧ b=decide (0<mixed f i j x)

def CanFlip (f : Energy) := ∃ s, Submod (recode f s)

theorem flipped (s : Bits) (x : Bits) (a b : Bool) (i j : Nat) :
    flipBits s (corner i j a b x)=corner i j (s i ^^ a) (s j ^^ b) (flipBits s x) := by
  funext k
  by_cases u : k=i
  · subst k; simp [flipBits,corner]
  by_cases v : k=j
  · subst k; simp [flipBits,corner,u]
  simp [flipBits,corner,u,v]

theorem mixedFlip (s : Bits) (x : Bits) (i j : Nat) (f : Energy) :
    mixed (recode f s) i j x=
      if s i ^^ s j then -mixed f i j (flipBits s x) else mixed f i j (flipBits s x) := by
  simp only [mixed,recode,flipped]
  cases s i <;> cases s j <;> simp <;> omega

theorem flipSupport (p : Supported vs f) (s : Bits) : Supported vs (recode f s) :=
  fun x y e => p _ _ (fun k m => by simp [flipBits,e _ m])

theorem colorsLaw (p : Supported vs f) (s : Bits) :
    Submod (recode f s) ↔ Colors (required vs f) s := by
  rw [downLaw (flipSupport p s)]
  constructor
  · rintro h i j b ⟨m,n,x,z,rfl⟩
    have d := h i m j n (flipBits s x)
    rw [mixedFlip,invert,gains] at d
    exact d z
  intro h i m j n x
  rw [mixedFlip,gains]
  exact fun z => h i j _ ⟨m,n,_,z,rfl⟩

theorem switchLaw (p : Supported vs f) : CanFlip f ↔ Balanced (required vs f) := by
  simp only [CanFlip,colorsLaw p,balance]

theorem obstruction (p : Supported vs f) (h : Switchable f) : Balanced (required vs f) := by
  obtain ⟨s,g⟩ := h
  exact (switchLaw p).mp ⟨s,CutModel.necessary g⟩

#print axioms switchLaw
#print axioms obstruction
end PairwiseCost
end Residual
end Alignment
end CutModel
