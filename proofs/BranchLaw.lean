import BranchScore
namespace Envelope
namespace HistoryBranches
open HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}

def continuation (q : Fin n) := Envelope.probe (visible n) (n+2) 1 (q.val+2)

def word (n : Nat) := Envelope.test (n+2) 1 [1]

theorem valid (s : Fin n → Bool) (q : Fin n) :
    Legal (visible n) (continuation q) ∧
    Separate (visible n) (graph s).row (continuation q) ∧
    Over (fun x => visible n x ∨ (continuation q).fresh x) (word n) :=
  allowed (graph s).bound (leaf q) (by simp [Over,visible]) 1

theorem exposes (s : Fin n → Bool) (q : Fin n) :
    Picks (Path (continuation q) (graph s).row) (word n) 1 ↔ s q=true := by
  rw [continuation,word,Envelope.threshold (graph s).bound (leaf q)
    (by simp [Over,visible]) (by simp) (by omega)]
  constructor
  · rintro ⟨m,b,p⟩
    have h := (Envelope.unique (score s q) b).2
    unfold price at h
    split at h
    · assumption
    omega
  intro e
  exact ⟨_,score s q,by simp [price,e]⟩

theorem law (s t : Fin n → Bool) :
    Substitutable (visible n) (graph s).row (graph t).row ↔ s=t := by
  rw [Envelope.full (graph s).bound (graph t).bound (graph s).diagonal (graph t).diagonal]
  constructor
  · intro h
    funext q
    have b := (h [q.val+2,1] (by simp [Over,visible];omega) (by simp) _ _).mp (score s q)
    have a := (Envelope.unique b (score t q)).2
    unfold price at a
    cases p : s q <;> cases z : t q <;> simp_all
  rintro rfl
  exact fun _ _ _ _ _ => Iff.rfl

#print axioms valid
#print axioms exposes
#print axioms law
end HistoryBranches
end Envelope
