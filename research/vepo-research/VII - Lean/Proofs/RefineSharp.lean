import PairCount
namespace Refinement
open Occupancy.Batch
variable {X K G : Type} {f : X → K} {g : X → G} {xs : List X} {bs : List (List X)}

variable {x y : X}

def Only (f : X → K) (g : X → G) (xs : List X) (x y : X) :=
  ∀ a∈xs, ∀ b∈xs, Split f g a b → (a=x ∧ b=y) ∨ (a=y ∧ b=x)

theorem atMost (p : Only f g xs x y) : gap f g xs≤1 := by
  induction xs with
  | nil => simp [gap,keys,Cache.pack]
  | cons a xs ih =>
    have t : Only f g xs x y :=
      fun b m c n => p b (by simp [m]) c (by simp [n])
    rcases extendsBy a xs f g with h|⟨h,⟨b,m,e⟩,u⟩
    · rw [h]; exact ih t
    have l := p a (by simp) b (by simp [m]) e
    have z : Safe f g xs := by
      intro i r j s c
      apply Classical.byContradiction
      intro no
      have := t i r j s ⟨c,no⟩
      grind
    rw [h,localLaw.mpr z]; decide

variable [DecidableEq X]
theorem atLeast (p : Split f g x y) (xs : List X) :
    both x y xs≤gap f g xs := by
  have t := positive f g xs
  unfold both
  split
  · next m =>
    have z : gap f g xs≠0 := fun h => p.2 (localLaw.mp h x m.1 y m.2 p.1)
    omega
  · exact t

theorem pointwise (p : Split f g x y) (a : Only f g xs x y) :
    gap f g xs=both x y xs := by
  have t := atLeast p xs
  have u := atMost a
  unfold both at *
  split
  · split at t <;> grind
  · next z =>
    apply localLaw.mpr
    intro v m w n e
    apply Classical.byContradiction
    intro no
    have := a v m w n ⟨e,no⟩
    grind

theorem least (d : xs.Nodup) (m : x∈xs) (n : y∈xs) (p : Split f g x y) (b : Nat) :
    lowerBound xs.length b ≤ cost (draws xs b) (pair f g)-cost (draws xs b) f := by
  have e : x≠y := by rintro rfl; exact p.2 rfl
  have t := lower (a:=fun s => gap f g s-both x y s) (xs:=draws xs b)
    (fun s _ => Int.sub_nonneg_of_le (atLeast p s))
  rw [addSub,pairs d m n e] at t
  rw [excess]
  omega

theorem sharp (d : xs.Nodup) (m : x∈xs) (n : y∈xs) (p : Split f g x y) (b : Nat) :
    cost (draws xs (b+2)) (pair f g)-cost (draws xs (b+2)) f=
       lowerBound xs.length (b+2) ↔ Only f g xs x y := by
  have e : x≠y := by rintro rfl; exact p.2 rfl
  rw [excess,← pairs d m n e]
  constructor
  · intro h i r j t a
    have u := zero (a:=fun s => gap f g s-both x y s) (xs:=draws xs (b+2))
      (fun s _ => Int.sub_nonneg_of_le (atLeast p s))
    rw [addSub,h,Int.sub_self] at u
    let l := i::j::List.replicate b i
    have v := u.mp rfl l (witness r t b)
    have z : gap f g l≠0 := fun eq => a.2 (localLaw.mp eq i (by simp [l]) j (by simp [l]) a.1)
    have c : x∈l ∧ y∈l := by
      unfold both at v
      split at v <;> grind
    simp only [l,List.mem_cons,List.mem_replicate] at c
    grind
  · intro h
    exact addExt fun l t => pointwise p (fun i r j q => h i (occurs t r) j (occurs t q))
#print axioms least
#print axioms sharp
end Refinement
