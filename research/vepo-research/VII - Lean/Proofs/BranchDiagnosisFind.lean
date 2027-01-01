import BranchDiagnosisList
namespace Envelope
namespace HistoryBranchDiagnosis
open HistoryBranchCompact HistoryBranchSize HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

def needs (mode : Option Bool) (ts : List (List (Event (Pattern n) E))) :=
  match mode with
  | none => reduced ts
  | some b => missing b ts

def absent (mode : Option Bool) (ts : List (List (Event (Pattern n) E))) (t : Pattern n) :=
  !(present (entries ts) t) &&
    match mode with
    | none => ask (Numbering.hits ts) t
    | some b => demandBit b (Numbering.hits ts) t

def find (mode : Option Bool) (ts : List (List (Event (Pattern n) E))) :=
  (candidates ts).find? (absent mode ts)

variable {mode : Option Bool}

theorem absentLaw : absent mode ts t=true ↔ t∈needs mode ts := by
  cases mode <;> simp only [absent,needs,Bool.and_eq_true,Bool.not_eq_true',Bool.eq_false_iff,
    Ne,presentLaw,askLaw,HistoryBranchAugment.demandLaw,HistoryBranchHierarchy.member,
    membership,and_comm]

theorem reaches (p : t∈needs mode ts) : ∃ u∈candidates ts, u∈needs mode ts := by
  cases mode with
  | none =>
    obtain ⟨⟨x,m,i,_,rfl⟩,_⟩ := HistoryBranchHierarchy.member.mp p
    exact ⟨_,localEdge (Numbering.included m) i,p⟩
  | some b =>
    obtain ⟨⟨x,m,h⟩,a⟩ := membership.mp p
    rcases h with ⟨⟨i,rfl⟩|v,_⟩|⟨i,rfl,_⟩
    · exact ⟨_,localEdge (Numbering.included m) i,p⟩
    · obtain ⟨y,c,o,u⟩ := sweep m v a
      exact ⟨y,c,membership.mpr ⟨⟨x,m,.inl ⟨.inr o,.inr (.inl o)⟩⟩,u⟩⟩
    exact ⟨_,localEdge (Numbering.included m) i,p⟩

theorem someLaw (h : find mode ts=some t) : t∈needs mode ts :=
  absentLaw.mp (List.find?_some h)

theorem noneLaw : find mode ts=none ↔ needs mode ts=[] := by
  rw [find,List.find?_eq_none,List.eq_nil_iff_forall_not_mem]
  constructor
  · intro h x p
    obtain ⟨u,c,e⟩ := reaches p
    exact h _ c (absentLaw.mpr e)
  exact fun a x _ p => a _ (absentLaw.mp p)

#print axioms absentLaw
#print axioms reaches
#print axioms someLaw
#print axioms noneLaw
end HistoryBranchDiagnosis
end Envelope
