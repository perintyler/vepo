import BudgetTransfer
namespace Cache
namespace BudgetOrder
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A B D : Type} {R : Moves A K E} {T : Moves B K D}
  {i : A → Prop} {j : B → Prop} {c : Cap K} {w v : List K}
variable {L : List (Event X E) → Prop} {g : Label X E A} {h : Label X E B}

def Preserves (L : List (Event X E) → Prop) (f : X → K)
    (g : Label X E A) (h : Label X E B) :=
  ∀ d, (∃ u, Follows L g f d u) → ∃ v, Follows L h f d v

theorem criterion :
    Preserves L f g h ↔
      ((∃ d u, Follows L g f d u) →
        Valid (Edges L h f) (Init L h) ∧ Contains (Edges L g f) (Edges L h f)) := by
  simp only [Preserves,Obligation.extend]
  exact BudgetOrder.law

theorem refinement (p : B → A)
    (r : ∀ q t, L (q++t) → p (h q t)=g q t) :
    Preserves L f g h := by
  rintro d ⟨u,a,b,c⟩
  refine ⟨fun s => u (p s),?_,?_,?_⟩
  · intro t m
    dsimp only
    rw [r [] t m]
    exact a t m
  · intro q t m
    dsimp only
    rw [r q t m]
    exact b q t m
  intro q e t m
  dsimp only
  rw [r q (e::t) m,r (q++[e]) t (by simpa)]
  exact c q e t m

theorem previewOrder {d n : Nat} (z : d≤n) :
    Preserves L f (observe f d) (observe f n) := by
  apply refinement (fun s => (s.1,s.2.take d))
  intro q t _
  simp [observe,List.take_take,Nat.min_eq_left z]

#print axioms criterion
#print axioms refinement
#print axioms previewOrder
end BudgetOrder
end Cache
