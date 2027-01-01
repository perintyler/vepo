import TransitionTally
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Transition
open Mean.Ratio
variable {m d j i : Nat} {us vs : List Nat}

def low := [2,2,2,4]
def high := [1,3,3,3]
def shared (m j : Nat) := List.replicate m 4 ++ List.replicate j 3
def repeatBlock (d : Nat) (us : List Nat) := (List.replicate d us).flatten
def book (m j d : Nat) (us : List Nat) := shared m j ++ repeatBlock d us

theorem parts (m j d : Nat) (us : List Nat) :
    (book m j d us).length=m+j+d*us.length ∧
    (book m j d us).sum=4*m+3*j+d*us.sum := by
  have h : (repeatBlock d us).length=d*us.length ∧ (repeatBlock d us).sum=d*us.sum := by
    induction d with
    | zero => simp [repeatBlock]
    | succ d ih =>
      rw [show repeatBlock (d+1) us=us++repeatBlock d us by simp [repeatBlock,List.replicate_succ],
        List.sum_append,List.length_append,ih.1,ih.2,Nat.succ_mul,Nat.succ_mul]
      omega
  simp [book,shared,h.1,h.2,Nat.add_assoc,Nat.mul_comm m,Nat.mul_comm j]

theorem allowedBook (m j d : Nat) (w : us=low ∨ us=high) : valid (book m j d us) := by
  intro x a
  simp only [book,shared,repeatBlock,List.mem_append,List.mem_flatten,List.mem_replicate] at a
  rcases a with (⟨_,rfl⟩|⟨_,rfl⟩)|⟨_,⟨_,rfl⟩,l⟩
  · decide
  · decide
  rcases w with rfl|rfl
  · simp [low] at l;omega
  simp [high] at l;omega

theorem replicated (f : Nat → Int) (m x : Nat) :
    total (List.replicate m x) f=m*((x:Int)*f x) := by
  unfold total
  rw [addExt (g:=fun _ => (x:Int)*f x)
    (fun _ h => by rw [(List.mem_replicate.mp h).2]),constant,List.length_replicate]

theorem bookValue (m j d : Nat) (us : List Nat) (f : Nat → Int) :
    total (book m j d us) f=m*(4*f 4)+j*(3*f 3)+d*total us f := by
  have h : total (repeatBlock d us) f=d*total us f := by
    induction d with
    | zero => simp [repeatBlock,total,add]
    | succ d ih =>
      rw [show repeatBlock (d+1) us=us++repeatBlock d us by simp [repeatBlock,List.replicate_succ]]
      unfold total at *
      rw [appendSum,ih,Int.natCast_succ];grind
  have e (xs ys : List Nat) : total (xs++ys) f=total xs f+total ys f := appendSum _ _ _
  unfold book shared
  rw [e,e,replicated f m 4,replicated f j 3,h]
  rfl

#print axioms parts
#print axioms bookValue
end Transition
end Marginal
end Occupancy
