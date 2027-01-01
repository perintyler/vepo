import ViewRefineDepth
namespace Envelope
namespace HistoryMenuChange
open HistoryColdRepair Cache.PastView HistoryBranchRepair HistoryBranchBoundary HistoryBranchDiagnosis HistoryBranchCompact HistoryBranchSize HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

open Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence
  Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder
  Cache.Compile Cache.BudgetCompare
variable {E O U : Type} {ts : List (List (Event (Pattern n) E))}

variable {D : List (Pattern n)} {rawOnly : Bool}

variable {mode : Option Bool} {xs : List (Pattern n)}

open Cache.SingletonTrace
variable {K : Type} {label : Label (Pattern n) E O} {key : Pattern n → K}
  {cap : Cap K} {b : Nat} {ys : List (Pattern n)}

variable {us : List (List (Event (Pattern n) E))} {anchor : List (Event (Pattern n) E)}
  {G : Nat → View K E → O}

open Cache.ViewLoop Cache.ViewShared Cache.ViewReset
variable {p : View K E → List K} {schedule : Label (Pattern n) E Nat}

open HistoryViewRepair Cache.Recode
variable {vs : List (List (Event (Pattern n) E))}

open HistoryFaithRepair

def coarse : List Word := [[3,5],[2,3,5]]
def fineMenu : List Word := coarse ++ [[2,5]]

theorem legalMenus : LegalList 2 coarse ∧ LegalList 2 fineMenu := by
  have h : LegalList 2 coarse := by
    intro w m
    simp only [coarse,List.mem_cons,List.not_mem_nil,or_false] at m
    rcases m with rfl|rfl
    · exact allowedPair (⟨1,by decide⟩ : Fin 2)
    exact permitted [(⟨0,by decide⟩ : Fin 2),⟨1,by decide⟩] 1
  refine ⟨h,?_⟩
  intro w m
  rcases List.mem_append.mp m with m|m
  · exact h _ m
  rw [List.mem_singleton.mp m]
  exact allowedPair (⟨0,by decide⟩ : Fin 2)

def encodeMenu (ws : List Word) := replies (n:=2) rawBit ws

theorem projection (s : Pattern 2) :
    (encodeMenu fineMenu s).take 2=encodeMenu coarse s := rfl

def bits (i : Nat) : Pattern 2 := fun j => i.testBit j.val
def acq (i : Nat) : Event (Pattern 2) Unit := (.ok (bits i),false)
def use (i : Nat) : Event (Pattern 2) Unit := (.ok (bits i),true)

def oldPath := [acq 0,acq 2,use 0]
def substitute := [acq 0,acq 3,use 0]
def firstPath := [acq 0,acq 1,acq 2,use 0]
def otherPath := [acq 0,acq 1,acq 3,use 1]
def suffixPath := firstPath++[acq 0]

def scanBoth (ws : List Word) :=
  let k := encodeMenu ws
  let c := HistoryFaithRepair.cost
  [ViewInterval.depths [oldPath] [substitute] k oldPath c,
   ViewInterval.depths [firstPath,otherPath] [suffixPath] k firstPath c,
   ViewInterval.depths [firstPath,otherPath] [] k firstPath c]

theorem computations :
    scanBoth coarse=[[0,1,2,3],[],[2,3,4]] ∧
    scanBoth fineMenu=[[],[1],[1,2,3,4]] := by
  decide +kernel

#print axioms legalMenus
#print axioms projection
#print axioms computations
end HistoryMenuChange
end Envelope
