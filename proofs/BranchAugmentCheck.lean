import BranchAugmentExact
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

def demandBit (rawOnly : Bool) (D : List (Pattern n)) (t : Pattern n) :=
  D.any fun s =>
    (((List.finRange n).any (change s t) || swapBit s t) &&
      (rawOnly || swapBit s t || together s t)) ||
    (List.finRange n).any fun i => change s t i && !(outsideBit D i)

theorem demandLaw : demandBit rawOnly D t=true ↔ Must rawOnly D t := by
  simp only [demandBit,List.any_eq_true,Bool.or_eq_true,Bool.and_eq_true,List.mem_finRange,
    true_and,changeLaw,swapLaw,togetherLaw,Bool.not_eq_true',Bool.eq_false_iff,Ne,outsideLaw,
    Must,Required,Above,or_assoc]

def present (A : List (Pattern n)) (t : Pattern n) :=
  A.any fun x => HistoryGroupPanel.pack x == HistoryGroupPanel.pack t

def missing (rawOnly : Bool) (ts : List (List (Event (Pattern n) E))) :=
  (cube n).filter fun t => demandBit rawOnly (Numbering.hits ts) t && !(present (entries ts) t)

theorem presentLaw {A : List (Pattern n)} : present A t=true ↔ t∈A := by
  simp [present,HistoryGroupPanel.packed]

theorem membership : t∈missing rawOnly ts ↔ Must rawOnly (Numbering.hits ts) t ∧ t∉entries ts := by
  simp only [missing,List.mem_filter,listed,true_and,Bool.and_eq_true,Bool.not_eq_true',
    Bool.eq_false_iff,Ne,presentLaw,demandLaw]

theorem empty : missing rawOnly ts=[] ↔ Supported rawOnly ts := by
  rw [List.eq_nil_iff_forall_not_mem,exact]
  simp [membership]

#print axioms demandLaw
#print axioms presentLaw
#print axioms membership
#print axioms empty
end HistoryBranchAugment
end Envelope
