import BranchWordCost
namespace Envelope
namespace HistoryBranchAdaptive
open Transcript HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat}
variable {w : Word}
variable {m : Nat}

open Classical in
noncomputable def run (s : Pattern n) : List (Pattern n) → ReaderTree
  | [] => .stop true
  | g::gs => .ask (sites (positive g)) fun v =>
      if ((positive g=[] ∨ v 1) ↔ clean s g=true) then run s gs else .stop false

theorem trial (s t : Pattern n) (gs : List (Pattern n)) :
    Valid t (run s gs) ∧
    (Transcript.trace (answers t) (run s gs)).length≤gs.length ∧
    (Transcript.readout (answers t) (run s gs)=true ↔ profile gs t=profile gs s) := by
  induction gs with
  | nil => simp [run,Valid,Transcript.trace,Transcript.readout,profile]
  | cons g gs ih =>
    have e : (positive g=[] ∨ answers t (sites (positive g)) 1) ↔ clean t g=true :=
      wordTest t g
    have a : Over (HistoryBranchClass.allowed n) (sites (positive g)) := visibleSites _
    simp only [Valid,run,Transcript.trace,Transcript.readout]
    split
    · next h =>
      have b := Bool.eq_iff_iff.mpr (e.symm.trans h)
      refine ⟨?_,by simpa using ih.2.1,?_⟩
      · intro w m
        rcases List.mem_cons.mp m with rfl|p
        · exact a
        exact ih.1 w p
      simp [profile,b,ih.2.2]
    next h =>
      have b : clean t g≠clean s g := fun z => h (e.trans (by rw [z]))
      simp [Transcript.trace,Transcript.readout,profile,b]
      exact a

#print axioms trial
end HistoryBranchAdaptive
end Envelope
