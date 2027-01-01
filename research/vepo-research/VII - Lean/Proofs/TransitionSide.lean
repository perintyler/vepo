import TransitionBook
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Transition
open Mean.Ratio
variable {m d j i : Nat} {us vs : List Nat}

def world (m j d : Nat) (us : List Nat) := emit 0 (book m j d us)

def side (T : Nat) (us vs : List Nat) :=
  us.length=T ∧ vs.length=T ∧ Bounded us 4 ∧ Bounded vs 4 ∧
  us.count 0=4 ∧ vs.count 0=4 ∧ (∀ x, x∈us ↔ x∈vs) ∧ Rare.collision us=Rare.collision vs

theorem identity (h : 0<m) (l : 4*m+3*j+10*d=T) :
    side T (world m j d low) (world m j d high) := by
  have a := allowedBook (us:=low) m j d (Or.inl rfl)
  have c := allowedBook (us:=high) m j d (Or.inr rfl)
  have y (us) : (world m j d us).count 0=4 := by
    cases m with
    | zero => omega
    | succ m =>
      unfold world book shared
      rw [List.replicate_succ,List.cons_append,List.cons_append,front]
  have u (us) (w : us=low ∨ us=high) : (world m j d us).length=T := by
    rw [world,length,(parts ..).2]
    have z : us.sum=10 := by rcases w with rfl|rfl <;> rfl
    rw [z,Nat.mul_comm d,l]
  refine ⟨u _ (Or.inl rfl),u _ (Or.inr rfl),bound _ a,bound _ c,y _,y _,?_,?_⟩
  · have e : (book m j d low).length=(book m j d high).length := by
      rw [(parts ..).1,(parts ..).1];rfl
    intro x
    exact ⟨fun b => present c (Nat.zero_le _) (by rw [← e];exact (between b).2),
      fun b => present a (Nat.zero_le _) (by rw [e];exact (between b).2)⟩
  let f := fun x : Nat => (x:Int)
  change tally (emit 0 (book m j d low)) f=tally (emit 0 (book m j d high)) f
  rw [tallyLaw,tallyLaw,bookValue,bookValue,show total low f=total high f by unfold f;decide]

#print axioms identity
end Transition
end Marginal
end Occupancy
