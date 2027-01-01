import PairwiseBuild
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

theorem oneTable (d : File) (i j : Nat) (x y : Bits) :
    mixed (fun z => d.tab (z d.i) (z d.j)) i j x =
    mixed (fun z => d.tab (z d.i) (z d.j)) i j y := by
  unfold mixed corner
  by_cases h : j=i
  · subst j
    by_cases a : d.i=i <;> by_cases b : d.j=i <;> simp [a,b] <;> omega
  by_cases a : d.i=i <;> by_cases b : d.i=j <;>
    by_cases c : d.j=i <;> by_cases e : d.j=j <;> simp [a,b,c,e,h] <;> omega

theorem staticPrice (fs : List File) (vs : List Nat) : Static vs (price fs) := by
  induction fs with
  | nil => intro i _ j _ x; rfl
  | cons d fs ih =>
    intro i m j r x
    have u := ih i m j r x
    have v := oneTable d i j x base
    simp only [mixed,price] at u v ⊢
    omega

def Pairwise (f : Energy) := ∃ fs, price fs=f

theorem representation (s : Supported vs f) : Pairwise f ↔ Static vs f := by
  constructor
  · rintro ⟨fs,rfl⟩
    exact staticPrice fs vs
  exact fun h => ⟨_,compiled s h⟩

def exactTest (t : Word) (ss : List Site) :=
  let vs := (ss.map Site.i).eraseDups
  vs.all fun i => vs.all fun j =>
    (interactions t ss i j).all fun d => decide (d=mixed (energy t ss) i j base)

theorem testLaw : exactTest t ss=true ↔ Pairwise (energy t ss) := by
  rw [representation (energySupport t ss)]
  simp only [exactTest,List.all_eq_true,List.mem_eraseDups,interactionsLaw,decide_eq_true_eq]
  constructor
  · exact fun h i m j r x => h i m j r _ ⟨x,rfl⟩
  rintro h i m j r d ⟨x,rfl⟩
  exact h i m j r x

#print axioms testLaw
end PairwiseCost
end Residual
end Alignment
end CutModel
