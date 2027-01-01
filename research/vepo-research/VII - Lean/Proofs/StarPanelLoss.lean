import StarPanelLaw
namespace Envelope
namespace HistoryStarPanel
open Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n a x y i : Nat}

theorem collapsed (q : Fin n) : groupReply n (q.val+1) ()=.verdict False := by
  change Shared.Answer.verdict (D:=Unit)
    (∀ j : Fin n, True → passes (panel n) (hist n (q.val+1)) j)=_
  apply congrArg Shared.Answer.verdict
  exact propext ⟨fun v => (pass q).mp (v q trivial) rfl,False.elim⟩

theorem loss (h : 2≤n) :
    ¬Represents (entries (QueryStar.sample n)) id (groupReply n) := by
  intro r
  have e := (r 1 (QueryStar.keys.mpr (by omega)) 2 (QueryStar.keys.mpr h)).mpr
  have bad : (1 : Nat)=2 := e (by
    rintro ⟨⟩
    exact (collapsed (n:=n) ⟨0,by omega⟩).trans (collapsed (n:=n) ⟨1,h⟩).symm)
  cases bad

def bit (x y : Nat) (q : Fin n) :=
  decide ((y=q.val+1) ↔ (x=q.val+1))

theorem honest (qs : List (Fin n)) :
    Honest (QueryStar.sample n) (reply n) qs bit := by
  intro x _ y _ q _
  rw [bit,decide_eq_true_iff,reads,reads,Shared.Answer.verdict.injEq]
  simp
  grind

theorem law (qs : List (Fin n)) :
    Recode.Faithful (corpus (QueryStar.sample n)) id
      (Numbering.number (QueryStar.sample n) (QueryBasis.reads (reply n) qs bit)) ↔
        ∀ i, i∈qs :=
  (QueryBasis.criterion (profiles n) (honest qs)).trans separation

#print axioms collapsed
#print axioms loss
#print axioms honest
#print axioms law
end HistoryStarPanel
end Envelope
