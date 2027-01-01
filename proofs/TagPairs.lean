import TagGrid
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

theorem rowPair (h : a≤1) :
    (meet (front p q a 0) (front p q a 1)).count true=p := by
  apply gridCount (a:=2-a)
  intro i
  rw [common,frontGrid h (by decide),frontGrid h (by decide),gridLaw,gridLaw,gridLaw]
  omega

theorem middlePair (p q : Nat) :
    (meet (front p q 0 1) (front p q 1 0)).count true=q := by
  apply gridCount (a:=2*p+3)
  intro i
  rw [common,frontGrid (by decide) (by decide),frontGrid (by decide) (by decide)]
  simp only [gridLaw]
  omega

theorem outerPair (p q : Nat) :
    (meet (front p q 0 0) (front p q 1 1)).count true=q-1 := by
  apply gridCount (a:=2*p+4)
  intro i
  rw [common,frontGrid (by decide) (by decide),frontGrid (by decide) (by decide)]
  simp only [gridLaw]
  omega

theorem columnPair (h : b≤1) :
    (meet (front p q 0 b) (front p q 1 b)).count true=0 := by
  apply emptyCount
  intro i
  rw [common,frontGrid (by decide) h,frontGrid (by decide) h]
  simp only [gridLaw]
  omega

theorem backPair (r : Nat) : (meet (back r 0) (back r 1)).count true=0 := by
  apply emptyCount
  intro i
  rw [common,backGrid,backGrid,gridLaw,gridLaw]
  omega

#print axioms outerPair
end Tags
end EndTrim
