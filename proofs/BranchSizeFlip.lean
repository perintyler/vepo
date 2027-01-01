import BranchSizeCount
namespace Envelope
namespace HistoryBranchSize
open HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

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

open HistoryBranchAdaptive HistoryBranchSupport
variable {gs : List (Pattern n)}

def Single (ts : List (List (Event (Pattern n) E))) (s : Pattern n) :=
  s∈Numbering.hits ts ∧ ∀ x∈entries ts, x=s

theorem singleAt (p : Single ts s) {x : Pattern n} (m : x∈Numbering.hits ts) : x=s :=
  p.2 _ (Numbering.included m)

def around (s : Pattern n) := (List.finRange n).map (toggled s)

theorem near (s t : Pattern n) : t∈around s ↔ ∃ i, t=toggled s i := by
  simp [around,eq_comm]

theorem aroundOnce (s : Pattern n) : (around s).Nodup := by
  refine mapOnce _ ?_ (List.nodup_finRange n)
  intro i j e
  by_cases h : i=j
  · exact h
  have r := congrFun e i
  simp [toggled,h] at r

theorem disjoint (a : t∈around s) (b : Swap s t) : False := by
  obtain ⟨i,rfl⟩ := (near _ _).mp a
  obtain ⟨⟨j,u,v⟩,⟨k,w,z⟩⟩ := b
  simp [toggled,u] at v
  simp [toggled,w] at z
  grind

theorem lower (p : Single ts s) : t∈reduced ts ↔ t∈around s := by
  rw [HistoryBranchHierarchy.member,near]
  constructor
  · rintro ⟨⟨x,m,i,_,e⟩,_⟩
    exact ⟨i,by rwa [singleAt p m] at e⟩
  rintro ⟨i,rfl⟩
  refine ⟨⟨s,p.1,i,?_,rfl⟩,fun h => flipNe _ _ (p.2 _ h)⟩
  intro y m r
  rw [singleAt p m] at r ⊢
  exact r

theorem upper (p : Single ts s) :
    t∈missing rawOnly ts ↔ t∈around s ++ opposites s := by
  rw [List.mem_append,opp]
  constructor
  · intro h
    obtain ⟨⟨x,m,r⟩,_⟩ := membership.mp h
    rw [singleAt p m] at r
    rw [near]
    rcases r with ⟨q,_⟩|⟨i,e,_⟩
    · exact q
    exact .inl ⟨i,e⟩
  rintro (a|b)
  · have v := (HistoryBranchHierarchy.chain ts).1 ((lower p).mpr a)
    cases rawOnly
    · exact v
    exact (HistoryBranchHierarchy.chain ts).2 v
  refine membership.mpr ⟨⟨s,p.1,.inl ⟨.inr b,.inr (.inl b)⟩⟩,?_⟩
  intro m
  rw [p.2 _ m] at b
  obtain ⟨⟨i,h,g⟩,_⟩ := b
  simp [h] at g

#print axioms singleAt
#print axioms near
#print axioms aroundOnce
#print axioms disjoint
#print axioms lower
#print axioms upper
end HistoryBranchSize
end Envelope
