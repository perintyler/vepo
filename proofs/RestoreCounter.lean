import RestoreFree
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

namespace Restore
variable [DecidableEq X] [DecidableEq K] {i j : I} {x y : X} {k : K} {D : Nat}
variable {xs ys : List X} {row : K → List X}

def bag : List Nat := [0,0,0,1,2,2,3]
def merge (x : Nat) := x-1
def rows (k : Nat) := if k=0 then [0,2] else if k=1 then [1,3] else [0,0]
def data (_ : Unit) := bag

theorem offTwo : loose [()] data merge 2 := by
  refine ⟨rows,?_,?_⟩
  · intro _ _ x _
    unfold rows
    split <;> first | rfl | split <;> rfl
  intro _ _
  change List.Perm [0,2,0,2,0,2,0,2,1,3,1,3,0,0] [0,0,0,1,2,2,3,0,0,0,1,2,2,3]
  decide

theorem offOne : ¬loose [()] data merge 1 := by
  rintro ⟨u,p,h⟩
  have a : (u 0).length=1 := p () List.mem_cons_self 0 (by decide)
  have b : (u 1).length=1 := p () List.mem_cons_self 2 (by decide)
  have c : (u 2).length=1 := p () List.mem_cons_self 3 (by decide)
  obtain ⟨x,r⟩ := List.length_eq_one_iff.mp a
  obtain ⟨y,s⟩ := List.length_eq_one_iff.mp b
  obtain ⟨z,t⟩ := List.length_eq_one_iff.mp c
  have v (n : Nat) (m : n∈bag) : n=x ∨ n=y ∨ n=z := by
    have e := (h () List.mem_cons_self).symm.subset (a:=n) (by
      simpa [Anonymous.copies,data] using m)
    simpa [data,bag,merge,r,s,t] using e
  have := v 0 (by decide)
  have := v 1 (by decide)
  have := v 2 (by decide)
  have := v 3 (by decide)
  grind

theorem gap :
    (∀ D, 0<D → (reconstruct [()] data merge D ↔ 4 ∣ D)) ∧
    loose [()] data merge 2 ∧ ¬loose [()] data merge 1 := by
  refine ⟨?_,offTwo,offOne⟩
  intro D q
  have p := necessary (by decide) offTwo
  rw [universalLaw,binaryLaw,factorLaw] at p
  rw [costLaw q,and_iff_right p]
  rfl

#print axioms gap
end Restore
end Posterior
end Occupancy
