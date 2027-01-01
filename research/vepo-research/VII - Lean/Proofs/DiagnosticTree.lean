import Diagnostic
namespace Diagnostic
open Shared Receipts Receipts.Policy Classical
variable {P K C L : Type} {n : Nat} {D : Signal P C} {k : P → K} {t A f g : Mask P}
  {R : Family P} {v w : K → L}

theorem next (rest : ReplyD P C L → Query P C L n) :
    Correct D k R A v (.ask t rest) ↔
    Correct D k (yes R t) (add A t) v (rest (.inl (labels k v t))) ∧
    ∀ c, Correct D k (bucket D R t c) A v (rest (.inr c)) := by
  constructor
  · intro h
    constructor
    · rintro i j w ⟨a,b⟩ ⟨d,e⟩ eq z
      apply h i j w a d (fun x m => eq x (Or.inl m))
      have l := labelsEq.mpr (show Agree k t v w from fun x m => eq x (.inr m))
      simp only [trace,answer,b,e,ite_true,l.symm]
      exact congrArg (_ :: ·) z
    · rintro c i j w ⟨a,b,s⟩ ⟨d,e,u⟩ eq z
      apply h i j w a d eq
      simp only [trace,answer,ite_eq_right b,ite_eq_right e,s,u]
      exact congrArg (_ :: ·) z
  · rintro ⟨l,r⟩ i j w a b eq z
    rw [trace,trace,List.cons.injEq] at z
    obtain ⟨u,h⟩ := z
    rw [← u] at h
    by_cases s : Clear t i <;> by_cases e : Clear t j <;> simp [answer,s,e] at u
    · simp only [answer,s,ite_true] at h
      exact l i j w ⟨a,s⟩ ⟨b,e⟩
        (fun x m => Or.elim m (eq x) (labelsEq.mp u x)) h
    · simp only [answer,ite_eq_right s] at h
      exact r _ i j w ⟨a,s,rfl⟩ ⟨b,e,u.symm⟩ eq h

theorem erase (varied : Variety L) {tree : Query P C L n}
    (h : Correct D k R A v tree) : Pay D k n R A := by
  induction tree generalizing R A with
  | stop => exact (lastD varied).mp h
  | ask t rest ih =>
    obtain ⟨s,e⟩ := (next rest).mp h
    exact ⟨t,ih _ s,fun c => ih _ (e c)⟩

theorem compileD (varied : Variety L) (p : Pay D k n R A) :
    ∃ tree : Query P C L n, ∀ v, Correct D k R A v tree := by
  induction n generalizing R A with
  | zero => exact ⟨.stop,fun _ => (lastD varied).mpr p⟩
  | succ n ih =>
    obtain ⟨t,s,e⟩ := p
    obtain ⟨l,b⟩ := ih s
    let r (c : C) := choose (ih (e c))
    refine ⟨.ask t (Sum.elim (fun _ => l) r), fun v => (next _).mpr ⟨b v,?_⟩⟩
    exact fun c => choose_spec (ih (e c)) v

theorem complete (v0 : L) (varied : Variety L) :
    (∃ tree : Query P C L n, ExactD D k R tree) ↔ Pay D k n R nilMask := by
  constructor
  · rintro ⟨tree,z⟩
    exact erase varied ((start tree).mp z (fun _ => v0))
  · intro h
    obtain ⟨tree,z⟩ := compileD varied h
    exact ⟨tree,(start tree).mpr z⟩
#print axioms complete
end Diagnostic
