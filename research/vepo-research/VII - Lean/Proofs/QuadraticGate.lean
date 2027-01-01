import QuadraticPivots
namespace Multilinear
namespace Quadratic
open Influence Cut
variable {i j n k d p q r : Nat} {f g : Signal} {x s : Word}

def pair : Signal
  | [true,true] => 0
  | _ => 1

theorem two : attain 1 1 2 2 := by
  refine ⟨pair,?_,?_,?_⟩
  · intro x _
    unfold pair
    split <;> simp
  · apply (degreeLaw _ _ _).mpr
    intro s m h
    have := List.count_le_length (a:=true) (l:=s)
    omega
  intro k w
  let a : List Word := [[true],[false]]
  let b : List Word := [[false],[true]]
  exact triangular (M:=table pair) (xs:=a) (ys:=b) (by
    simp [pivots,a,b,table,pair])
    (by simp [a]) (by simp [b]) w

def gate : Signal
  | [false,false,s,t] => if s && t then 0 else 1
  | [false,true,s,t] => if !s && t then 1 else 0
  | [true,false,s,t] => if s && !t then 1 else 0
  | [true,true,s,t] => if s || t then 1 else 0
  | _ => 0

theorem truth : binary 4 gate := by
  intro x _
  unfold gate
  split <;> (try split) <;> simp

theorem orderTwo : degreeLE 4 2 gate := by
  apply (degreeLaw _ _ _).mpr
  intro s m h
  have a : s∈cube 4 := member.mpr m
  simp only [cube,List.map_cons,List.map_nil,List.cons_append,List.nil_append,
    List.mem_cons,List.not_mem_nil,or_false] at a
  clear m
  rcases a with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> simp at h
  all_goals simp only [coeff,branch,delta,gate,Bool.false_and,Bool.true_and,
    Bool.false_or,Bool.true_or,Bool.not_true,Bool.not_false,ite_true,ite_false,
    Bool.false_eq_true] <;> grind

theorem four : attain 2 2 2 4 := by
  refine ⟨gate,truth,orderTwo,?_⟩
  intro k w
  let a : List Word := [[false,true],[true,false],[false,false],[true,true]]
  exact triangular (M:=table gate) (xs:=a) (ys:=a) (by
    simp [pivots,a,table,gate])
    (by simp [a]) (by simp [a]) w

#print axioms four
end Quadratic
end Multilinear
