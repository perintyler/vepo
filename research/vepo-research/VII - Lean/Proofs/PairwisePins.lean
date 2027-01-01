import PairwiseSystem
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

theorem heldLeft (p : i∈D) (x : Bits) : mixed (residual f D v) i j x=0 := by
  have e (b) : force D v (corner i j false b x)=force D v (corner i j true b x) := by
    funext k
    by_cases q : k=i
    · subst k; simp [force,p]
    simp [force,corner,q]
  simp only [mixed,residual,e]
  omega

theorem heldRight (p : j∈D) (x : Bits) : mixed (residual f D v) i j x=0 := by
  have e (b) : force D v (corner i j b false x)=force D v (corner i j b true x) := by
    funext k
    by_cases q : k=j
    · subst k; simp [force,p]
    simp [force,corner,q]
  simp only [mixed,residual,e]
  omega

theorem intact (p : i∉D) (q : j∉D) (x : Bits) :
    mixed (residual f D v) i j x=mixed f i j (force D v x) := by
  have e (a b) : force D v (corner i j a b x)=corner i j a b (force D v x) := by
    funext k
    by_cases l : k=i
    · subst k; simp [force,corner,p]
    by_cases r : k=j
    · subst k; simp [force,corner,q,l]
    simp [force,corner,l,r]
  simp only [mixed,residual,e]

theorem unionLaw {b : Bool} :
    delete (required vs f) D i j b ↔ ∃ v, required vs (residual f D v) i j b := by
  constructor
  · rintro ⟨p,q,m,n,x,z,rfl⟩
    have e : mixed (residual f D x) i j x=mixed f i j x := by
      rw [intact p q,show force D x x=x by funext k; simp [force]]
    exact ⟨x,m,n,x,by rw [e];exact z,by rw [e]⟩
  rintro ⟨v,m,n,x,z,rfl⟩
  have p : i∉D := fun d => z (heldLeft d x)
  have q : j∉D := fun d => z (heldRight d x)
  rw [intact p q] at z ⊢
  exact ⟨p,q,m,n,_,z,rfl⟩

theorem fixedLaw (p : Supported vs f) :
    (∀ v, Submod (recode (residual f D v) s)) ↔ Colors (delete (required vs f) D) s := by
  have h (v : Bits) : Supported vs (residual f D v) :=
    fun x y e => p _ _ (fun k m => by simp [force,e k m])
  simp only [colorsLaw (h _),Colors,unionLaw]
  constructor
  · exact fun r i j b ⟨v,m⟩ => r v i j b m
  exact fun r v i j b m => r i j b ⟨v,m⟩

theorem commonLaw (p : Supported vs f) :
    (∃ s, ∀ v, Submod (recode (residual f D v) s)) ↔ Balanced (delete (required vs f) D) := by
  simp only [fixedLaw p,balance]

#print axioms unionLaw
#print axioms commonLaw
end PairwiseCost
end Residual
end Alignment
end CutModel
