import StarPanelGraph
namespace Envelope
namespace HistoryStarPanel
open Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n a x y i : Nat}

def request (q : Fin n) : Request := ⟨q.val+1,[0],none⟩

def panel (n : Nat) : Panel (vis n) (n+1) (Fin n) (Fin n) Unit where
  base := hist n 0
  ask := request
  ok := by
    intro q
    exact ⟨q.isLt,by simp [request,Over,vis],by simp [request],
      fun h => Nat.succ_ne_zero _ ((picks q).mp h).symm⟩
  group := fun q j => j=q
  status := fun _ _ => .ready

theorem pass (q : Fin n) :
    passes (panel n) (hist n a) q ↔ a≠q.val+1 := by
  change (∀ u∈[Action.absent], Pass (vis n) (n+1) (hist n a).row (q.val+1) [0] u) ↔ _
  simp [Pass,picks]

theorem separate (q : Fin n) :
    ¬Substitutable (vis n) (hist n 0).row (hist n (q.val+1)).row := by
  intro s
  have z := allPass (panel n) q
  change passes (panel n) (hist n 0) q at z
  rw [honors (panel n) s] at z
  exact (pass q).mp z rfl

def reply (n x : Nat) (q : Fin n) := Joint.observe (contract (panel n)) (hist n x) q

theorem reads (q : Fin n) :
    reply n a q=.verdict (a≠q.val+1) := by
  change Shared.Answer.verdict (D:=Unit)
    (∀ j : Fin n, j=q → passes (panel n) (hist n a) j)=_
  simp [pass]

theorem difference (q : Fin n) :
    reply n a q≠reply n 0 q ↔ a=q.val+1 := by
  rw [reads,reads]
  simp

#print axioms pass
#print axioms separate
#print axioms reads
#print axioms difference
end HistoryStarPanel
end Envelope
