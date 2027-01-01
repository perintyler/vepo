import DoubleBound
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

theorem equal (p : allowed is obs code 2 key) :
    refines is obs key (signature is obs code) := by
  intro x a y b g
  by_cases e : x=y
  · rw [e]
  refine Prod.ext (p.1 x a y b g) (List.map_congr_left ?_)
  intro i m
  obtain ⟨row,h,r⟩ := p.2
  obtain ⟨u,q⟩ := includes h r a
  have v := (includes h r b).1
  rw [← g] at v
  have l := constraints h r m x
  have j := constraints h r m y
  rw [← g] at j
  rcases twoOnly q u v e with t|t <;> simp [t,e,Ne.symm e] at l j <;> omega

theorem singleLength (p : ∀ y∈xs, key y=key x → y=x) :
    (block key xs (key x)).length=xs.count x := by
  rw [List.count_eq_countP,List.countP_eq_length_filter]
  apply congrArg List.length
  apply List.filter_congr
  intro z m
  apply Bool.eq_iff_iff.mpr
  simp only [decide_eq_true_eq,beq_iff_eq]
  exact ⟨p z m,fun e => congrArg key e⟩

theorem pairLength (e : x≠y) (g : key x=key y) (p : ∀ z∈xs, key z=key x → z=x ∨ z=y) :
    (block key xs (key x)).length=xs.count x+xs.count y := by
  apply Int.ofNat_inj.mp
  rw [blockSum,Int.natCast_add,← Hall.Seed.Anonymous.sumAt,← Hall.Seed.Anonymous.sumAt,← addBoth]
  apply addExt
  intro z m
  by_cases a : z=x
  · subst z;simp [Hall.bit,e]
  by_cases b : z=y
  · subst z;simp [Hall.bit,a,g]
  have w : key z≠key x := fun t => (p z m t).elim a b
  simp [Hall.bit,a,b,w]

#print axioms equal
end Double
end Combined
end Posterior
end Occupancy
