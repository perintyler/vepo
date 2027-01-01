import BudgetContain
namespace Cache
namespace BudgetOrder
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A B D : Type} {R : Moves A K E} {T : Moves B K D}
  {i : A → Prop} {j : B → Prop} {c : Cap K} {w v : List K}

theorem binary : Transfers R i T j ↔ Binary R i T j := by
  constructor
  · exact fun h d _ => h d
  intro b d a
  obtain ⟨v,x⟩ := includeAll a b
  exact carry v x d a

theorem law :
    Transfers R i T j ↔ ((∃ d, Can R i d) → Valid T j ∧ Contains R T) := by
  constructor
  · rintro h ⟨d,a⟩
    exact includeAll a (binary.mp h)
  intro h d a
  obtain ⟨v,x⟩ := h ⟨d,a⟩
  exact carry v x d a

theorem iffBudget :
    (∀ c, Can R i c ↔ Can T j c) ↔
    (¬(∃ d, Can R i d) ∧ ¬(∃ d, Can T j d)) ∨
    (Valid R i ∧ Valid T j ∧ Contains R T ∧ Contains T R) := by
  classical
  constructor
  · intro h
    by_cases a : ∃ d, Can R i d
    · obtain ⟨d,b⟩ := a
      obtain ⟨v,x⟩ := includeAll b (fun c _ => (h c).mp)
      obtain ⟨w,y⟩ := includeAll ((h d).mp b) (fun c _ => (h c).mpr)
      exact .inr ⟨w,v,x,y⟩
    exact .inl ⟨a,fun ⟨d,b⟩ => a ⟨d,(h d).mpr b⟩⟩
  rintro (⟨a,b⟩|⟨v,w,x,y⟩) c
  · exact ⟨fun h => False.elim (a ⟨c,h⟩),fun h => False.elim (b ⟨c,h⟩)⟩
  exact ⟨carry w x c,carry v y c⟩

#print axioms binary
#print axioms law
#print axioms iffBudget
end BudgetOrder
end Cache
