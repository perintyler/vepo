import BranchCompactFlip
namespace Envelope
namespace HistoryBranchCompact
open HistoryBranchSize HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

def maximal (ts : List (List (Event (Pattern n) E))) :=
  let D := Numbering.hits ts
  D.all fun s => (List.finRange n).all fun i =>
    !(HistoryBranchHierarchy.high D s i) || present (entries ts) (toggled s i)

theorem reducedTest (ts : List (List (Event (Pattern n) E))) :
    maximal ts=true ↔ Complete ts HistoryBranchAdaptive.answers := by
  rw [HistoryBranchHierarchy.demandLaw]
  simp only [maximal,List.all_eq_true,List.mem_finRange,true_implies,Bool.or_eq_true,
    Bool.not_eq_true',Bool.eq_false_iff,Ne,highLaw,presentLaw,demand]
  constructor
  · rintro h _ ⟨s,m,i,a,rfl⟩
    exact (h s m i).resolve_left (fun e => e a)
  intro h s m i
  by_cases a : topAt (Numbering.hits ts) s i
  · exact .inr (h _ ⟨s,m,i,a,rfl⟩)
  exact .inl a

def run (ts : List (List (Event (Pattern n) E))) :=
  [maximal ts,check false ts,check true ts]

theorem law (ts : List (List (Event (Pattern n) E))) :
    (maximal ts=true ↔ Complete ts HistoryBranchAdaptive.answers) ∧
    (check false ts=true ↔ Complete ts answer) ∧
    (check true ts=true ↔ Complete ts HistoryBranchRaw.raw) :=
  ⟨reducedTest ts,jointTest ts,rawTest ts⟩

#print axioms reducedTest
#print axioms law
end HistoryBranchCompact
end Envelope
