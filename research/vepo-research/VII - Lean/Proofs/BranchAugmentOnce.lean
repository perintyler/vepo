import BranchAugmentCheck
namespace Envelope
namespace HistoryBranchAugment
open HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

theorem once (n : Nat) : (cube n).Nodup := by
  let g : Nat → Pattern n := fun m i => m.testBit i.val
  have h (l : List Nat) (d : l.Nodup) (p : ∀ i∈l, i<2^n) : (l.map g).Nodup := by
    induction l with
    | nil => exact .nil
    | cons x l ih =>
      obtain ⟨a,b⟩ := List.nodup_cons.mp d
      refine List.nodup_cons.mpr ⟨?_,ih b (fun i m => p i (List.mem_cons_of_mem _ m))⟩
      intro z
      obtain ⟨i,m,e⟩ := List.mem_map.mp z
      have r : i=x := (HistoryGroupPanel.within (p i (by simp [m])) (p x (by simp))).mp
        (fun j => congrFun e j)
      exact a (r ▸ m)
  exact h _ List.nodup_range (fun _ m => List.mem_range.mp m)

theorem unique (rawOnly : Bool) (ts : List (List (Event (Pattern n) E))) :
    (missing rawOnly ts).Nodup := (once n).filter _

def add (ts : List (List (Event (Pattern n) E))) (l : List (Pattern n)) :=
  ts ++ l.map (fun t => [((Except.ok t : Except E (Pattern n)),false)])

theorem stable (ts : List (List (Event (Pattern n) E))) (l : List (Pattern n)) :
    Numbering.hits (add ts l)=Numbering.hits ts ∧ entries (add ts l)=entries ts ++ l := by
  induction l with
  | nil => simp [add]
  | cons x l ih =>
    simp [add,Numbering.hits,entries,List.flatMap_append] at ih ⊢
    rw [ih]
    rfl

#print axioms once
#print axioms unique
#print axioms stable
end HistoryBranchAugment
end Envelope
