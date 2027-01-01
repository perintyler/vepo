import BranchAugmentOnce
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

theorem grows {D' : List (Pattern n)} (a : D ⊆ D') (b : D' ⊆ D)
    (h : Must rawOnly D t) : Must rawOnly D' t := by
  obtain ⟨x,p,r⟩ := h
  refine ⟨x,a p,?_⟩
  rcases r with r|⟨i,e,z⟩
  · exact .inl r
  refine .inr ⟨i,e,?_⟩
  rintro ⟨y,u,v⟩
  exact z ⟨y,b u,v⟩

theorem minimal {ts' : List (List (Event (Pattern n) U))}
    (a : Numbering.hits ts ⊆ Numbering.hits ts')
    (b : Numbering.hits ts' ⊆ Numbering.hits ts)
    (h : Supported rawOnly ts') : missing rawOnly ts ⊆ entries ts' := by
  intro x m
  exact forced h (grows a b (membership.mp m).1)

theorem repair (l : List (Pattern n)) :
    Supported rawOnly (add ts l) ↔ missing rawOnly ts ⊆ l := by
  rw [exact,(stable ts l).1,(stable ts l).2]
  constructor
  · intro h x m
    obtain ⟨p,q⟩ := membership.mp m
    exact (List.mem_append.mp (h x p)).resolve_left q
  intro p x r
  by_cases a : x∈entries ts
  · exact List.mem_append.mpr (.inl a)
  exact List.mem_append.mpr (.inr (p (membership.mpr ⟨r,a⟩)))

theorem completed (rawOnly : Bool) (ts : List (List (Event (Pattern n) E))) :
    Supported rawOnly (add ts (missing rawOnly ts)) :=
  (repair _).mpr (fun _ p => p)

theorem least {l : List (Pattern n)} (h : Supported rawOnly (add ts l)) :
    (missing rawOnly ts).length≤l.length :=
  (unique _ _).length_le_of_subset ((repair l).mp h)

theorem law (ts : List (List (Event (Pattern n) E))) (l : List (Pattern n)) :
    (Complete (add ts l) HistoryBranchRaw.raw ↔ missing true ts ⊆ l) ∧
    (Complete (add ts l) answer ↔ missing false ts ⊆ l) := by
  rw [HistoryBranchCorpus.rawLaw,HistoryBranchCorpus.law]
  exact ⟨repair (rawOnly:=true) l,repair (rawOnly:=false) l⟩

#print axioms grows
#print axioms minimal
#print axioms repair
#print axioms completed
#print axioms least
#print axioms law
end HistoryBranchAugment
end Envelope
