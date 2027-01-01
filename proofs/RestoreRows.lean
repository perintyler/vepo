import PosteriorBinary
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

namespace Restore
variable [DecidableEq X] [DecidableEq K] {i j : I} {x y : X} {k : K} {D : Nat}
variable {xs ys : List X} {row : K → List X}

def block (key : X → K) (xs : List X) (k : K) :=
  xs.filter (fun x => decide (key x=k))

def exactRows (is : List I) (obs : I → List X) (key : X → K) (D : Nat) (row : K → List X) :=
  ∀ i∈is, ((obs i).flatMap (row ∘ key)).Perm (copies (obs i) D)

def onKey (is : List I) (obs : I → List X) (key : X → K) (D : Nat) (row : K → List X) :=
  ∀ i∈is, ∀ x∈obs i, (row (key x)).length=D ∧ ∀ y∈row (key x), key y=key x

def reconstruct (is : List I) (obs : I → List X) (key : X → K) (D : Nat) :=
  ∃ row, onKey is obs key D row ∧ exactRows is obs key D row

def divides (is : List I) (obs : I → List X) (key : X → K) (D : Nat) :=
  ∀ i∈is, ∀ x∈obs i, (block key (obs i) (key x)).length ∣ D*(obs i).count x

theorem copiesCount (xs : List X) (D : Nat) (x : X) :
    (copies xs D).count x=D*xs.count x := by
  induction D with
  | zero => simp [Anonymous.copies]
  | succ n ih =>
    have h : copies xs (n+1)=xs++copies xs n := by simp [Anonymous.copies,List.replicate_succ]
    rw [h,List.count_append,ih,Nat.succ_mul,Nat.add_comm]

theorem countRow (h : ∀ y∈xs, ∀ z∈row (key y), key z=key y) (x : X) :
    (xs.flatMap (row ∘ key)).count x=(block key xs (key x)).length*(row (key x)).count x := by
  induction xs with
  | nil => simp [block]
  | cons z xs ih =>
    have t := ih (fun y m => h y (List.mem_cons_of_mem _ m))
    rw [List.flatMap_cons,List.count_append,t]
    by_cases e : key z=key x
    · simp [block,e,Nat.add_mul,Nat.add_comm]
    have m : x∉row (key z) := fun r => e (h _ List.mem_cons_self _ r).symm
    simp [block,e,List.count_eq_zero_of_not_mem m]

theorem constraints (h : onKey is obs key D row) (p : exactRows is obs key D row)
    (m : i∈is) (x : X) :
    (block key (obs i) (key x)).length*(row (key x)).count x=D*(obs i).count x := by
  rw [← countRow (fun y r => (h i m y r).2),← copiesCount]
  exact List.perm_iff_count.mp (p i m) _

#print axioms constraints
end Restore
end Posterior
end Occupancy
