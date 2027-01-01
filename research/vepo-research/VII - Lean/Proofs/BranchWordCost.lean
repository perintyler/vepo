import BranchClassify
namespace Envelope
namespace HistoryBranchAdaptive
open Transcript HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat}
variable {w : Word}
variable {m : Nat}

abbrev ReaderTree := Transcript.Tree Word (Nat → Prop) Bool

def answers (s : Pattern n) := outcome (complement s)

def Valid (s : Pattern n) (r : ReaderTree) :=
  ∀ w∈Transcript.trace (answers s) r, Over (HistoryBranchClass.allowed n) w

def Decides (s : Pattern n) (r : ReaderTree) :=
  ∀ t : Pattern n, Valid t r ∧ (Transcript.readout (answers t) r=true ↔ t=s)

theorem traceMenu (r : ReaderTree) (a : Decides s r) :
    Recognizes ((Transcript.trace (answers s) r).map (extract n)) s := by
  intro z h
  have e : Transcript.readout (answers s) r=Transcript.readout (answers z) r := by
    apply Transcript.stable
    intro v p
    apply (HistoryBranchClass.law s z ((a s).1 v p)).mpr
    exact (List.map_inj_left.mp h (extract n v) (List.mem_map_of_mem p)).symm
  exact (a z).2.mp (e.symm.trans ((a s).2.mpr rfl))

theorem cost (r : ReaderTree) (a : Decides s r) :
    (codes s).length ≤ (Transcript.trace (answers s) r).length := by
  simpa using HistoryBranchPool.lower (traceMenu r a)

#print axioms traceMenu
#print axioms cost
end HistoryBranchAdaptive
end Envelope
