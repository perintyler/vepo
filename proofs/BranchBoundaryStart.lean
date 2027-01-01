import BranchDiagnosisLaw
namespace Envelope
namespace HistoryBranchBoundary
open HistoryBranchDiagnosis HistoryBranchCompact HistoryBranchSize HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

def border (ts : List (List (Event (Pattern n) E))) := (entries ts).flatMap around

theorem width (ts : List (List (Event (Pattern n) E))) :
    (border ts).length=(entries ts).length*n := by
  have p := linear ts
  rw [candidates,List.length_append,List.length_map] at p
  exact Nat.add_left_cancel p

theorem neighbor (p : s∈entries ts) (i : Fin n) : toggled s i∈border ts :=
  List.mem_flatMap.mpr ⟨s,p,(near _ _).mpr ⟨i,rfl⟩⟩

def Closed (b : Bool) (ts : List (List (Event (Pattern n) E))) :=
  ∀ t∈border ts, t∉missing b ts

theorem take (p : Closed rawOnly ts) (a : s∈Numbering.hits ts)
    (m : t∈border ts) (r : Required s t) (q : Above s t) : t∈entries ts := by
  apply Classical.byContradiction
  exact fun z => p t m (membership.mpr ⟨⟨s,a,.inl ⟨r,.inr q⟩⟩,z⟩)

theorem cross (p : Closed rawOnly ts) (a : s∈Numbering.hits ts)
    (m : t∈border ts) (q : Swap s t) : t∈entries ts :=
  take p a m (.inr q) (.inl q)

theorem start (p : Closed rawOnly ts) (a : s∈Numbering.hits ts) (q : Swap s t) :
    ∃ u∈entries ts, Swap s u := by
  obtain ⟨⟨i,h,_⟩,j,g,_⟩ := q
  have d : i≠j := fun e => by subst j; simp [h] at g
  have v := take p a (neighbor (Numbering.included a) j)
    (.inl ⟨j,rfl⟩) (.inr ⟨i,h,by simp [toggled,d,h]⟩)
  have u : Swap s (toggled (toggled s j) i) :=
    ⟨⟨i,h,by simp [toggled,d,h]⟩,j,g,by simp [toggled,Ne.symm d,g]⟩
  exact ⟨_,cross p a (neighbor v i) u,u⟩

#print axioms width
#print axioms neighbor
#print axioms take
#print axioms cross
#print axioms start
end HistoryBranchBoundary
end Envelope
