import TargetScan
namespace Envelope
namespace Target
open QueryDAG Transcript Pool
variable {m a b i j k x y n : Nat} {w : Word} {q : Q} {E : Extension} {α : Type}

noncomputable def fixed (m : Nat) (F : Nat → α) : Plan α :=
  fun _ _ => scan m F (active m F) 0

theorem upperBound (m : Nat) (F : Nat → α) :
    Correct m F (fixed m F) ∧
    ∀ a, (trace (observe m a) (run (fixed m F) m a)).length = ((active m F).length+1)/2 := by
  have z (a) := validScan F a 0 (m:=m) (w:=active m F) (fun _ t => (membership.mp t).1)
  constructor
  · intro a l
    rw [run,fixed,(z a).1]
    split
    · rfl
    rename_i h
    by_cases p : a=0
    · simp [p]
    exact Classical.byContradiction fun e => h (membership.mpr ⟨⟨by omega,l⟩,Ne.symm e⟩)
  exact fun a => (z a).2

theorem optimum (m : Nat) (F : Nat → α) (k : Nat) :
    (∃ f : Plan α, Correct m F f ∧
      ∀ a ≤ m, (trace (observe m a) (run f m a)).length ≤ k) ↔
    ((active m F).length+1)/2 ≤ k := by
  constructor
  · rintro ⟨f,h,y⟩
    have := lowerBound h
    have := y _ (Nat.zero_le _)
    omega
  exact fun h => ⟨_,(upperBound m F).1,fun a _ => by rw [(upperBound m F).2 a];exact h⟩

theorem withoutAdvice (m : Nat) (F : Nat → α) (k : Nat) :
    (∃ t : Tree Q Result α, ∀ a ≤ m, readout (observe m a) t=F a ∧
      (trace (observe m a) t).length ≤ k) ↔ ((active m F).length+1)/2 ≤ k := by
  constructor
  · rintro ⟨t,b⟩
    exact (optimum m F k).mp ⟨fun _ _ => t,fun a h => (b a h).1,fun a h => (b a h).2⟩
  intro h
  exact ⟨scan m F (active m F) 0,fun a y =>
    ⟨(upperBound m F).1 a y,Nat.le_trans (Nat.le_of_eq ((upperBound m F).2 a)) h⟩⟩

theorem identity (m k : Nat) :
    (∃ t : Tree Q Result Nat, ∀ a ≤ m, readout (observe m a) t=a ∧
      (trace (observe m a) t).length ≤ k) ↔ (m+1)/2 ≤ k := by
  have e : active m id = PrivateQuery.labels m := List.filter_eq_self.mpr (by
    intro i p;simp only [decide_eq_true_eq];exact Nat.ne_of_gt (PrivateQuery.listed.mp p).1)
  simpa only [id_eq,e,PrivateQuery.labels,List.length_range'] using withoutAdvice m id k

#print axioms optimum
#print axioms withoutAdvice
#print axioms identity
end Target
end Envelope
