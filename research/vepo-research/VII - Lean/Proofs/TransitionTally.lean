import TransitionEmit
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Transition
open Mean.Ratio
variable {m d j i : Nat} {us vs : List Nat}

def tally (us : List Nat) (f : Nat → Int) := add us (fun x => f (us.count x))
def total (us : List Nat) (f : Nat → Int) := add us (fun x => (x:Int)*f x)

theorem front (i x : Nat) (us : List Nat) :
    (emit i (x::us)).count i=x := by
  have n : i∉emit (i+1) us := fun h => by have := between h;omega
  simp [emit,List.count_append,List.count_eq_zero_of_not_mem n]

theorem tailCount (n : j∈emit (i+1) us) (x : Nat) :
    (emit i (x::us)).count j=(emit (i+1) us).count j := by
  have l : i≠j := by have := between n;omega
  simp [emit,List.count_append,List.count_replicate,l]

theorem bound (i : Nat) (h : valid us) : Bounded (emit i us) 4 := by
  induction us generalizing i with
  | nil => intro x m;cases m
  | cons x xs ih =>
    intro y n
    rw [emit,List.mem_append,List.mem_replicate] at n
    rcases n with ⟨_,rfl⟩|t
    · rw [front]; exact (h _ List.mem_cons_self).2
    rw [tailCount t]
    exact ih (i+1) (fun _ m => h _ (List.mem_cons_of_mem _ m)) _ t

theorem tallyLaw (us : List Nat) (i : Nat) (f : Nat → Int) :
    tally (emit i us) f=total us f := by
  induction us generalizing i with
  | nil => rfl
  | cons x xs ih =>
    unfold tally total at *
    rw [show emit i (x::xs)=List.replicate x i++emit (i+1) xs from rfl,
      appendSum,add,← ih (i+1)]
    congr 1
    · rw [addExt (g:=fun _ => f x) (by
        intro z m
        obtain ⟨_,rfl⟩ := List.mem_replicate.mp m
        exact congrArg f (front _ x xs)),constant,List.length_replicate]
    exact addExt (fun _ n => congrArg f (tailCount n x))

#print axioms bound
#print axioms tallyLaw
end Transition
end Marginal
end Occupancy
