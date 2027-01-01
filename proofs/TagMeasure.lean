import TagProduct
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

noncomputable def tally (R : X → Nat → Nat → Prop) (x : X) (d p q i j : Nat) :=
  total p q (tag R x d i j 0) (tag R x d i j 1) (tag R x d i j 2)

noncomputable def measure (R : X → Nat → Nat → Prop) (d p q r : Nat) (x : X) :=
  tally R x d p q 0 d +
  ((2:Int)^r-1)*tally R x d p q 0 (d-1) +
  ((2:Int)^r-1)*tally R x d p q 1 d

theorem rightCount (t : 0<d) (h : 0<q) :
    volume (allWords (2*p+2*q+4)) (allWords (2*r+2)) (fit R x d p q r)=
      measure R d p q r x := by
  rw [productRule _ _ (view R x d p q 0 (d-1)) (view R x d p q 1 d) (view R x d p q 0 d)
    (fun m => Below m (back r 0)) (fun m => Below m (back r 1)) (fit R x d p q r) (fun l => viewFull) (fun l m => fitLaw t)]
  have y : (back r 0).length=2*r+2 := backSize (by decide)
  have z : (back r 1).length=2*r+2 := backSize (by decide)
  rw [pairHits y z,maskHits y,maskHits z,backPair,backCount,backCount]
  unfold view
  rw [leftCount _ _ _ h,leftCount _ _ _ h,leftCount _ _ _ h]
  simp [measure,tally]

#print axioms rightCount
end Tags
end EndTrim
