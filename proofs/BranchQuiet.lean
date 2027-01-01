import PoolWordLaw
namespace Envelope
namespace HistoryBranchClass
open HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat}
variable {w : Word}

def short (n : Nat) : Extension := ⟨fun x => x=n+2,fun _ => [0]⟩

def allowed (n : Nat) := fun x => visible n x ∨ (attach n).fresh x

theorem apart (s : Pattern n) : Separate (visible n) (graph s).row (short n) := by
  have a := (HistoryBranchPair.valid s).2.1
  exact ⟨fun _ p b => a.1 _ p (.inl b),
    fun _ _ _ p => ⟨p.1,fun b => (a.2 _ _ _ p).2 (.inl b)⟩⟩

theorem removeTip (s : Pattern n) (d : x≠n+3) :
    row2 s x c k ↔ Path (short n) (graph s).row x c k := by
  constructor
  · intro h
    cases h with
    | old e => exact .old e
    | self e => exact .self (e.resolve_right d)
    | @step _ y _ _ e p r =>
      have a := e.resolve_right d
      simp [attach,a] at p
      subst y
      exact .step a (by simp [short] : 0∈(short n).parents x)
        (.old (HistoryBranchPair.fromOld (Nat.zero_le _) r))
  intro h
  cases h with
  | old e => exact .old e
  | self e => exact .self (.inl e)
  | @step _ y _ _ e p r =>
    simp [short] at p
    subst y
    have a : x=n+2 := e
    exact .step (.inl e) (by simp [attach,a] : 0∈(attach n).parents x)
      (.old ((Envelope.fromOld (apart s) (Nat.zero_le _)).mp r))

#print axioms apart
#print axioms removeTip
end HistoryBranchClass
end Envelope
