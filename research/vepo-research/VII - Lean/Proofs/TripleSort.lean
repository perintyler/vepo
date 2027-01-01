import TripleHit
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Triples
variable {k n : Nat} {us : List Nat} {g : Energy}

theorem commute (f : Energy) (i j : Nat) :
    marginal (marginal f i) j=marginal (marginal f j) i := by
  by_cases e : i=j
  · rw [e]
  funext x
  have h (a b : Bool) : corner i j a b x=corner j i b a x := by
    funext l;unfold corner;split <;> split <;> simp_all
  rw [gradient,gradient]
  simp only [mixed,h]
  omega

theorem expanded (f : Energy) (i j k : Nat) :
    third f i j k=marginal (marginal (marginal f i) j) k := by
  rw [third,show mixed f i j=marginal (marginal f i) j by funext x;rw [gradient]]

theorem swapFirst (f : Energy) (i j k : Nat) : third f i j k=third f j i k := by
  rw [expanded,expanded,commute f]

theorem swapLast (f : Energy) (i j k : Nat) : third f i j k=third f i k j := by
  rw [expanded,expanded,commute (marginal f i)]

theorem repeated (f : Energy) (i j : Nat) (x : Bits) : third f i j j x=0 := by
  rw [expanded,gradient]
  have u (a b : Bool) : corner j j a b x=setAt x j a := by
    funext l; by_cases h : l=j <;> simp [corner,setAt,h]
  simp only [mixed,u]
  omega

theorem repeatLeft (f : Energy) (i j : Nat) (x : Bits) : third f i i j x=0 := by
  rw [swapLast,swapFirst,repeated]

theorem canonical {P : Nat → Prop} (s : P i) (m : P j) (q : P k)
    (e : third f i j k x≠0) :
    ∃ a b c, P a ∧ P b ∧ P c ∧ a<b ∧ b<c ∧ third f a b c x≠0 := by
  have l : i≠j := by rintro rfl;exact e (repeatLeft ..)
  have r : j≠k := by rintro rfl;exact e (repeated ..)
  have w : i≠k := by rintro rfl;rw [swapFirst] at e;exact e (repeated ..)
  by_cases a : i<j
  · by_cases b : j<k
    · exact ⟨_,_,_,s,m,q,a,b,e⟩
    rw [swapLast] at e
    by_cases u : i<k
    · exact ⟨_,_,_,s,q,m,u,by omega,e⟩
    rw [swapFirst] at e
    exact ⟨_,_,_,q,s,m,by omega,a,e⟩
  rw [swapFirst] at e
  by_cases b : i<k
  · exact ⟨_,_,_,m,s,q,by omega,b,e⟩
  rw [swapLast] at e
  by_cases u : j<k
  · exact ⟨_,_,_,m,q,s,u,by omega,e⟩
  rw [swapFirst] at e
  exact ⟨_,_,_,q,m,s,by omega,by omega,e⟩

#print axioms canonical
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel
