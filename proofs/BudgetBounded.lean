import BudgetLarge
namespace Cache
namespace BudgetOrder
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A B D : Type} {R : Moves A K E} {T : Moves B K D}
  {i : A → Prop} {j : B → Prop} {c : Cap K} {w v : List K}
variable {m b : Nat}

theorem restricted : Bounded m b R i T j ↔
    Slots m R i T j ∧ ((∃ c, Can R i c) → Large m b R T) := by
  constructor
  · intro h
    exact ⟨fun n => h _ (Nat.le_refl _) (fun _ => Nat.zero_le _),
      fun ⟨_,a⟩ => coverLarge a h⟩
  rintro ⟨slots,x⟩ d low high a
  obtain ⟨clean,cold,cap⟩ := Obligation.law.mp (slots _ (zero m a))
  refine Obligation.law.mpr ⟨clean,cold,?_⟩
  intro t
  have f := Obligation.fits cap t
  by_cases h : m < b*(least cap t).length
  · obtain ⟨s,y⟩ := x ⟨_,a⟩ t _ f.1 (fun _ => (Obligation.mem cap).mp) h
    obtain ⟨u,z⟩ := a
    exact ⟨u s,z.2.1 _,fun _ p => must z (y _ ((Obligation.mem cap).mpr p))⟩
  exact ⟨least cap t,⟨f.1,f.2.1,Nat.le_trans (costs _ high)
    (Nat.le_trans (Nat.le_of_not_lt h) low)⟩,fun _ => (Obligation.mem cap).mpr⟩

theorem spectrum (m b : Nat) :
    (∀ (R T : Moves Unit Bool Unit), Bounded m b R unchecked T unchecked →
      Transfers R unchecked T unchecked) ↔ m<b := by
  constructor
  · intro h
    apply Nat.lt_of_not_ge
    intro z
    exact (sharp z).2 (h _ _ (sharp z).1)
  exact fun z _ _ => (bounded z).mpr

#print axioms restricted
#print axioms spectrum
end BudgetOrder
end Cache
