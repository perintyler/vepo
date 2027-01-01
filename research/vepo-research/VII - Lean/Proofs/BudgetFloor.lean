import BudgetScale
namespace Cache
namespace BudgetOrder
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A B D : Type} {R : Moves A K E} {T : Moves B K D}
  {i : A → Prop} {j : B → Prop} {c : Cap K} {w v : List K}

def Bounded (m b : Nat) (R : Moves A K E) (i : A → Prop) (T : Moves B K D) (j : B → Prop) :=
  ∀ c, m ≤ c.bytes → (∀ k, c.weight k ≤ b) → Can R i c → Can T j c

def Two (m : Nat) (R : Moves A K E) (i : A → Prop) (T : Moves B K D) (j : B → Prop) :=
  ∀ c, m ≤ c.bytes → (∀ k, c.weight k = 0 ∨ c.weight k = m+1) → Can R i c → Can T j c

theorem two (m : Nat) : Transfers R i T j ↔ Two m R i T j := by
  constructor
  · exact fun h d _ _ => h d
  intro h
  apply binary.mpr
  intro d z a
  apply (same m).mp
  apply h _ (Nat.le_add_left _ _) _ ((same m).mpr a)
  intro k
  have w := z k
  rcases (show d.weight k=0 ∨ d.weight k=1 by omega) with e|e <;> simp [raise,e]

theorem bounded {m b : Nat} (r : m < b) : Transfers R i T j ↔ Bounded m b R i T j := by
  constructor
  · exact fun h d _ _ => h d
  intro h
  apply (two m).mpr
  intro d z w
  apply h d z
  intro k
  have := w k
  omega

#print axioms two
#print axioms bounded
end BudgetOrder
end Cache
