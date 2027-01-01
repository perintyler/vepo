import CorpusSupport
namespace Cache
namespace Support
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {Q A : Type} {ts : List (List (Event X E))}

theorem complete (ts : List (List (Event X E))) (f : X → K) :
    (∀ (obs : X → Unit → Bool) (dec : K → Unit → Bool),
      Answers ts f obs dec → ∀ x q, dec (f x) q=obs x q) ↔ ∀ x, x∈entries ts := by
  classical
  constructor
  · intro h x
    let obs : X → Unit → Bool := fun y _ => decide (y∈entries ts)
    have ok : Answers ts f obs (fun _ _ => true) :=
      Support.law.mpr (fun y p _ => (decide_eq_true p).symm)
    exact of_decide_eq_true (h _ _ ok x ()).symm
  exact fun h _ _ a x => Support.law.mp a x (h x)

theorem decoder {obs : X → Q → A} :
    (∃ dec, Answers ts f obs dec) ↔ Nonempty (K → Q → A) ∧
      ∀ x∈entries ts, ∀ y∈entries ts, f x=f y → ∀ q, obs x q=obs y q := by
  classical
  constructor
  · rintro ⟨dec,h⟩
    have z := Support.law.mp h
    exact ⟨⟨dec⟩,fun x p y r e q => by rw [← z x p q,← z y r q,e]⟩
  rintro ⟨⟨d⟩,h⟩
  let pick (k : K) (q : Q) :=
    if p : ∃ x∈entries ts, f x=k then obs (Classical.choose p) q else d k q
  refine ⟨pick,Support.law.mpr ?_⟩
  intro x p q
  have e : ∃ y∈entries ts, f y=f x := ⟨x,p,rfl⟩
  unfold pick
  rw [dite_eq_left e]
  exact h _ (Classical.choose_spec e).1 _ p (Classical.choose_spec e).2 q

#print axioms complete
#print axioms decoder
end Support
end Cache
