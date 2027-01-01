import BudgetPair
namespace Cache
namespace BudgetOrder
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A B D : Type} {R : Moves A K E} {T : Moves B K D}
  {i : A → Prop} {j : B → Prop} {c : Cap K} {w v : List K}
variable {m b : Nat}

open Cache.Compile

theorem lift {d e : Cap K} (z : Can R i d) (h : ∀ u, Fits d u → Fits e u) : Can R i e := by
  obtain ⟨u,a,y,x⟩ := z
  exact ⟨u,a,fun s => h _ (y s),x⟩

theorem pairLower {d : Cap Nat} (a : holds true d) : 2 ≤ d.entries := by
  apply Nat.le_of_not_lt
  intro y
  apply examples.2.1
  apply lift (free a)
  exact fun _ h => ⟨h.1,Nat.le_trans h.2.1 (by dsimp;omega),h.2.2⟩

theorem pairBound (z : b*2 ≤ m) :
    Bounded m b (Edges (corpus sample) (label true) id) (Init (corpus sample) (label true))
      (Edges (corpus sample) (label false) id) (Init (corpus sample) (label false)) := by
  intro d low high a
  apply lift examples.1
  intro u h
  exact ⟨h.1,Nat.le_trans h.2.1 (pairLower a),Nat.le_trans (costs _ high)
    (Nat.le_trans (Nat.mul_le_mul_left b h.2.1) (Nat.le_trans z low))⟩

theorem pairFail : ¬Preserves (corpus sample) id (label true) (label false) := by
  simp only [Preserves,Obligation.extend]
  exact fun a => examples.2.2.2 (a splitCost examples.2.2.1)

theorem ceiling (m b : Nat) :
    (∀ (L : List (Event Nat Unit) → Prop) (g h : Label Nat Unit Nat),
      Bounded m b (Edges L g id) (Init L g) (Edges L h id) (Init L h) →
        Preserves L id g h) ↔ m<b*2 := by
  constructor
  · intro a
    apply Nat.lt_of_not_ge
    exact fun z => pairFail (a _ _ _ (pairBound z))
  exact fun z _ _ _ => (sameCorpus z).mpr

#print axioms lift
#print axioms pairLower
#print axioms pairBound
#print axioms pairFail
#print axioms ceiling
end BudgetOrder
end Cache
