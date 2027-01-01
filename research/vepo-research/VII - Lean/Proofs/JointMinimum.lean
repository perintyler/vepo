import JointProfile
namespace Occupancy
namespace Posterior
namespace Combined
open Batch Marginal
open scoped Classical
variable {I X Y Z K C : Type} {is : List I} {obs : I → List X} {key : X → K}
variable {code : X → C} {x y : X} {i j : I}
variable [DecidableEq X]

def refines (is : List I) (obs : I → List X) (key : X → K) (code : X → C) :=
  ∀ x, used is obs x → ∀ y, used is obs y → key x=key y → code x=code y

def joint (is : List I) (obs : I → List X) (code : X → C) (x : X) :=
  (code x,profile is obs x)

theorem absent (h : ¬used is obs x) (m : i∈is) : (obs i).count x=0 :=
  List.count_eq_zero_of_not_mem (fun u => h (List.mem_flatMap.mpr ⟨i,m,u⟩))

theorem classify : universal is obs key ↔ refines is obs key (profile is obs) := by
  rw [universalLaw,binaryLaw,factorLaw]
  constructor
  · exact fun p _ a _ b e => profileEq p a b e
  intro p i m j r x y h
  by_cases a : used is obs x
  · by_cases b : used is obs y
    · have u := List.map_inj_left.mp (p x a y b h)
      apply Nat.eq_of_mul_eq_mul_left (pos a)
      rw [← Nat.mul_assoc,u i m,Nat.mul_assoc,Nat.mul_comm ((obs i).count y),
        ← Nat.mul_assoc,← u j r,Nat.mul_assoc,Nat.mul_comm ((obs j).count x)]
    simp [absent b m,absent b r]
  simp [absent a m,absent a r]

theorem minimum :
    refines is obs key (joint is obs code) ↔
      refines is obs key code ∧ universal is obs key := by
  rw [classify]
  constructor
  · intro h
    exact ⟨fun x a y b e => congrArg Prod.fst (h x a y b e),
      fun x a y b e => congrArg Prod.snd (h x a y b e)⟩
  rintro ⟨p,q⟩ x a y b e
  exact Prod.ext (p x a y b e) (q x a y b e)

theorem valid (is : List I) (obs : I → List X) (code : X → C) :
    refines is obs (joint is obs code) code ∧ universal is obs (joint is obs code) :=
  minimum.mp (fun _ _ _ _ e => e)

#print axioms minimum
end Combined
end Posterior
end Occupancy
