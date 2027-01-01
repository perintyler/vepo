import JointBuild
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

def signature (is : List I) (obs : I → List X) (code : X → C) (x : X) :=
  (code x,is.map (fun i => (obs i).count x))

def small (is : List I) (obs : I → List X) (key : X → K) :=
  ∀ x, used is obs x → ∀ y, used is obs y → x≠y → key x=key y →
    ∀ z, used is obs z → key z=key x → z=x ∨ z=y

omit [DecidableEq X] in
theorem twoOnly (p : xs.length=2) (m : x∈xs) (r : y∈xs) (e : x≠y) :
    xs=[x,y] ∨ xs=[y,x] := by
  match xs with
  | [] => contradiction
  | [a] => simp at p
  | a::b::l =>
    have h : l=[] := by simpa using p
    subst l
    simp only [List.mem_cons,List.not_mem_nil,or_false] at m r
    grind

theorem includes {row : K → List X} (h : onKey is obs key 2 row)
    (p : exactRows is obs key 2 row) (m : used is obs x) :
    x∈row (key x) ∧ (row (key x)).length=2 := by
  obtain ⟨i,r,w⟩ := List.mem_flatMap.mp m
  refine ⟨?_,(h i r x w).1⟩
  have k := constraints h p r x
  have a := List.count_pos_iff.mpr w
  apply List.count_pos_iff.mp
  exact Nat.pos_of_mul_pos_left (by rw [k];omega :
    0<(block key (obs i) (key x)).length*(row (key x)).count x)

theorem bounded (p : allowed is obs code 2 key) : small is obs key := by
  obtain ⟨row,h,r⟩ := p.2
  intro x a y b e g z d f
  obtain ⟨m,n⟩ := includes h r a
  have v := (includes h r b).1
  rw [← g] at v
  have u := (includes h r d).1
  rw [f] at u
  rcases twoOnly n m v e with t | t <;> simp [t,or_comm] at u ⊢ <;> assumption

#print axioms bounded
end Double
end Combined
end Posterior
end Occupancy
