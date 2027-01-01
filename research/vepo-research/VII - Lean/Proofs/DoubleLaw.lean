import DoubleEqual
namespace Occupancy
namespace Posterior
namespace Combined
open Batch Marginal
open scoped Classical
variable {I X Y Z K C : Type} {is : List I} {obs : I → List X} {key : X → K}
variable {code : X → C} {x y : X} {i j : I}
variable [DecidableEq X]

open Restore
variable {D : Nat} {other : X → Z}

namespace Double
variable {z : X} {xs : List X}

theorem linked (p : refines is obs key (signature is obs code))
    (a : used is obs x) (b : used is obs y) (g : key x=key y) (m : i∈is) :
    (obs i).count x=(obs i).count y :=
  List.map_inj_left.mp (congrArg Prod.snd (p x a y b g)) i m

theorem doubleLaw : allowed is obs code 2 key ↔
    refines is obs key (signature is obs code) ∧ small is obs key := by
  refine ⟨fun p => ⟨equal p,bounded p⟩,?_⟩
  rintro ⟨p,d⟩
  refine ⟨fun x a y b e => congrArg Prod.fst (p x a y b e),(Restore.law (by decide)).mpr ⟨?_,?_⟩⟩
  · intro i m j r x y g
    by_cases a : used is obs x
    · by_cases b : used is obs y
      · rw [linked p a b g m,linked p a b g r]
      simp [absent b r,absent b m]
    simp [absent a r,absent a m]
  intro i m x r
  have l (z) (u : z∈obs i) : used is obs z := List.mem_flatMap.mpr ⟨i,m,u⟩
  by_cases e : ∃ y, used is obs y ∧ x≠y ∧ key x=key y
  · obtain ⟨y,b,t,g⟩ := e
    rw [pairLength t g (fun z u => d x (l _ r) y b t g z (l _ u)),
      linked p (l _ r) b g m,Nat.two_mul]
    exact Nat.dvd_refl _
  have z (y) (u : y∈obs i) (g : key y=key x) : y=x :=
    Classical.byContradiction (fun h => e ⟨y,l _ u,Ne.symm h,g.symm⟩)
  rw [singleLength z]
  exact Nat.dvd_mul_left _ _

#print axioms doubleLaw
end Double
end Combined
end Posterior
end Occupancy
