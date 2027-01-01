import BranchCompactCount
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

def flips (rawOnly : Bool) (xs : List (Pattern n)) (s : Pattern n) :=
  (List.finRange n).all fun i =>
    let t := toggled s i
    !(rawOnly || together s t) || present xs t

def witnesses (D xs : List (Pattern n)) :=
  (List.finRange n).all fun i => D.any fun x => present xs (toggled x i)

def check (rawOnly : Bool) (ts : List (List (Event (Pattern n) E))) :=
  let D := Numbering.hits ts
  let xs := entries ts
  (D.all fun s => covered xs s && flips rawOnly xs s) &&
    (rawOnly || D.isEmpty || witnesses D xs)

theorem flipTest (xs : List (Pattern n)) (s : Pattern n) (b : Bool) :
    (covered xs s && flips b xs s)=true ↔
    ∀ t, Required s t → (b=true ∨ Above s t) → t∈xs := by
  simp only [Bool.and_eq_true,coverage,flips,List.all_eq_true,List.mem_finRange,true_implies,
    Bool.or_eq_true,Bool.not_eq_true',Bool.eq_false_iff,Ne,togetherLaw,presentLaw,Above]
  constructor
  · rintro ⟨a,f⟩ t (⟨i,rfl⟩|z) h
    · rcases h with p|q|p
      · exact (f i).resolve_left (fun z => z (.inl p))
      · exact a _ q
      exact (f i).resolve_left (fun z => z (.inr p))
    exact a _ z
  intro h
  refine ⟨fun t p => h t (.inr p) (.inr (.inl p)),?_⟩
  intro i
  by_cases v : toggled s i∈xs
  · exact .inr v
  left
  rintro (q|q)
  · exact v (h _ (.inl ⟨i,rfl⟩) (.inl q))
  exact v (h _ (.inl ⟨i,rfl⟩) (.inr (.inr q)))

theorem rawTest (ts : List (List (Event (Pattern n) E))) :
    check true ts=true ↔ Complete ts HistoryBranchRaw.raw := by
  rw [HistoryBranchCorpus.rawLaw]
  simp only [check,Bool.true_or,Bool.and_true,List.all_eq_true,flipTest,true_or,true_implies,RawSupport]

theorem jointTest (ts : List (List (Event (Pattern n) E))) :
    check false ts=true ↔ Complete ts answer := by
  rw [HistoryBranchCorpus.law]
  simp only [check,Bool.false_or]
  rw [Bool.and_eq_true]
  simp only [List.all_eq_true,flipTest,Bool.false_eq_true,
    false_or,JointSupport,Bool.or_eq_true,witnesses,List.mem_finRange,true_implies,
    List.any_eq_true,presentLaw,List.isEmpty_iff]
  cases Numbering.hits ts <;> simp
  grind

#print axioms flipTest
#print axioms rawTest
#print axioms jointTest
end HistoryBranchCompact
end Envelope
