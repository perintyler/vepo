import MeanLaw
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Mean
variable {w : X → Int} {r : Int}

def score (T b : Nat) (z : Record X) := ((T-z.2.2:Nat):Int)^b

def estimate (T b n : Nat) (zs : List (Record X)) (_ : Unit) :=
  sample T n (score T b) zs

theorem zipSum (xs : List X) (i : Nat) (f : X → Int)
    (m : X → Nat) (g : Record X → Int)
    (h : ∀ x j, g (x,j,m x)=f x) :
    add ((xs.zipIdx i).map (fun z => (z.1,z.2,m z.1))) g=
      add xs (fun x => f x) := by
  induction xs generalizing i with
  | nil => rfl
  | cons x xs ih =>
    rw [List.zipIdx_cons,List.map_cons,add,add,ih,h x i]

variable [DecidableEq X]

theorem expected (xs : List X) (b : Nat) :
    add (report xs) (score xs.length b)=gain xs b := by
  apply zipSum xs 0 (weight xs b) (fun x => xs.count x) (score xs.length b)
  intro x j
  simp only [score,weight,Int.natCast_sub (List.count_le_length (a:=x) (l:=xs))]

theorem upper (v : 0<xs.length) (p : 0<n) (b : Nat) (l : 48*(xs.length-1)≤n) :
    succeeds (report xs) n [()] (estimate xs.length b n) (gain xs b) := by
  have h := guarantee (xs:=report xs) (w:=score xs.length b)
    (by rw [reportLength];exact v) p (fun _ => Int.pow_nonneg (by omega))
    (by rw [reportLength];exact l)
  unfold accurate at h
  rw [reportLength,expected] at h
  simpa only [succeeds,failures,estimate,add,Int.add_zero,List.length_cons,List.length_nil,
    reportLength,Int.natCast_succ,Int.natCast_zero,Int.zero_add,Int.one_mul] using h

#print axioms expected
#print axioms upper
end Mean
end Marginal
end Occupancy
