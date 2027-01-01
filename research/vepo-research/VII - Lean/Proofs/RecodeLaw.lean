import RecodeWeight
namespace Cache
namespace Recode
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare Cache.Support
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {J : Type} {L : List (Event X E) → Prop} {g : Label X E O}
  {r : X → J} {s : O} {k : K} {j : J} {c : Cap J} {x : X}

def Faithful (L : List (Event X E) → Prop) (f : X → K) (r : X → J) :=
  Merges L f r ∧ Merges L r f

theorem transfer (a : Merges L f r) (n : dst.entries≤c.entries) (b : dst.bytes≤c.bytes)
    (z : ∀ x, Demand L x → c.weight (r x) ≤ dst.weight (f x)) :
    (∃ u, Follows L g f dst u) → ∃ u, Follows L g r c u := by
  rw [Obligation.criterion,Obligation.criterion]
  rintro ⟨p,q,v⟩
  refine ⟨?_,?_,Recode.space a n b z v⟩
  · rintro _ e _ ⟨l,⟨x,w⟩,t,m,rfl,u,rfl⟩
    cases x with
    | ok => cases u
    | error y =>
      cases u
      exact p _ _ _ ⟨l,_,t,m,rfl,rfl,rfl⟩
  intro s i k m
  obtain ⟨x,_,_,y⟩ := supply a m
  exact q s i _ y

theorem law (a : Faithful L f r) (n : dst.entries=c.entries) (b : dst.bytes=c.bytes)
    (z : ∀ x, Demand L x → c.weight (r x) = dst.weight (f x)) :
    (∃ u, Follows L g f dst u) ↔ ∃ u, Follows L g r c u :=
  ⟨Recode.transfer a.1 (Nat.le_of_eq n) (Nat.le_of_eq b) (fun x m => Nat.le_of_eq (z x m)),
    Recode.transfer a.2 (Nat.le_of_eq n.symm) (Nat.le_of_eq b.symm) (fun x m => Nat.le_of_eq (z x m).symm)⟩

theorem mirror (a : Merges L r f) (dst : Cap K) :
    ∃ c : Cap J, dst.entries=c.entries ∧ dst.bytes=c.bytes ∧
      ∀ x, Demand L x → c.weight (r x)=dst.weight (f x) := by
  classical
  let weight (j : J) := if h : ∃ x, Demand L x ∧ r x=j then
    dst.weight (f (Classical.choose h)) else 0
  refine ⟨⟨dst.entries,dst.bytes,weight⟩,rfl,rfl,?_⟩
  intro x z
  have m : ∃ y, Demand L y ∧ r y=r x := ⟨x,z,rfl⟩
  change weight (r x)=_
  unfold weight
  rw [dite_eq_left m]
  exact congrArg dst.weight (a x z _ (success (Classical.choose_spec m).1)
    (Classical.choose_spec m).2)

#print axioms transfer
#print axioms law
#print axioms mirror
end Recode
end Cache
