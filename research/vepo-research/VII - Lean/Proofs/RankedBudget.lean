import RankedNecessary
namespace Envelope
namespace RankedFork
open AuditWalk Leaves
variable {I : Nat → Prop} {ids w xs : Word} {a b i j x y c n m B d k e T : Nat} {E : Extension}

open Transcript
variable {ys zs : Word}

theorem subset (u : ys ⊆ xs) (v : Solved I B xs e k T) : Solved I B ys e k T := by
  obtain ⟨t,l,h⟩ := v
  exact ⟨t,l,fun p i m => h p i (u m)⟩

theorem sufficient (h : Below (visible ids) B) (m : Many (visible ids))
    (g : Listed (visible ids) B xs) (a : can ids (k-e) xs=true) (T : Nat) :
    Solved (visible ids) B xs e k T := by
  induction k generalizing xs e T with
  | zero =>
    apply trivialPlan
    simpa [can] using a
  | succ k ih =>
    by_cases u : k<e
    · rw [show k+1-e=0 by omega] at a
      exact trivialPlan (by simpa [can] using a)
    have z := a
    rw [show k+1-e=k-e+1 by omega,can,Bool.or_eq_true,decide_eq_true_eq] at z
    rcases z with l|r
    · exact trivialPlan l
    obtain ⟨t,w,b⟩ := List.any_eq_true.mp r
    obtain ⟨s,v⟩ := Bool.and_eq_true_iff.mp b
    obtain ⟨q,l,y⟩ := realize h m T (member g w)
    have law : ∀ i∈xs, ∀ p, bit p i q=t i := by
      intro i e p
      rw [Bool.eq_iff_iff]
      exact y i (g _ e) p
    have cover : xs ⊆ part xs t false++part xs t true := by
      intro i r
      simp [inside,r]
    refine subset cover (join q l ?_ ?_ (ih (routeDown g t false) s)
      (ih (routeDown g t true) v) ?_)
    · intro i r p
      exact (law i (inside.mp r).1 p).trans (inside.mp r).2
    · intro i r p
      exact (law i (inside.mp r).1 p).trans (inside.mp r).2
    intro r U
    have sub : part xs t false++part xs t true ⊆ xs := by
      intro i f
      rcases List.mem_append.mp f with l|l <;> exact (inside.mp l).1
    exact subset sub (ih (e:=e-1) g (by rwa [show k-(e-1)=k+1-e by omega]) U)

theorem decideBudget (h : Below (visible ids) B) (m : Many (visible ids))
    (g : Listed (visible ids) B xs) (d : xs.Nodup) (T : Nat) :
    Solved (visible ids) B xs e k T ↔ can ids (k-e) xs=true := by
  refine ⟨?_,fun a => sufficient h m g a T⟩
  rintro ⟨t,_,v⟩
  let p : Policies (visible ids) B := fun _ => Ballot.lead _ _
  exact necessary h g d p ⟨t,v p⟩

#print axioms sufficient
#print axioms decideBudget
end RankedFork
end Envelope
