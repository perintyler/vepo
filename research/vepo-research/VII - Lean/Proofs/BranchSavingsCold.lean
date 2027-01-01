import BranchSizeLaw
namespace Envelope
namespace HistoryBranchSavings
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

open HistoryBranchAdaptive HistoryBranchSupport
variable {gs : List (Pattern n)}

def credited (l A : List (Pattern n)) := (l.filter (present A)).length

theorem discount {l v A : List (Pattern n)} (hl : l.Nodup) (hv : v.Nodup)
    (eq : ∀ t, t∈v ↔ t∈l ∧ t∉A) : v.length+credited l A=l.length := by
  have m : v.length=(l.filter fun t => !(present A t)).length := by
    apply sameSize hv (hl.filter _)
    intro x
    simp only [eq,List.mem_filter,Bool.not_eq_true',Bool.eq_false_iff,Ne,presentLaw]
  rw [m,credited,Nat.add_comm,splitCount]

theorem updates {ts' : List (List (Event (Pattern n) U))}
    (a : Numbering.hits ts ⊆ Numbering.hits ts')
    (b : Numbering.hits ts' ⊆ Numbering.hits ts)
    (h : entries ts ⊆ entries ts') (r : Bool) :
    (missing r ts').length+credited (missing r ts) (entries ts')=(missing r ts).length := by
  apply discount (HistoryBranchAugment.unique _ _) (HistoryBranchAugment.unique _ _)
  intro t
  rw [membership,membership]
  exact ⟨fun ⟨m,z⟩ => ⟨⟨grows b a m,fun e => z (h e)⟩,z⟩,fun ⟨⟨m,_⟩,z⟩ => ⟨grows a b m,z⟩⟩

theorem creditedLaw (p : s∈Numbering.hits ts) (a : ∀ x∈Numbering.hits ts, x=s)
    (r : Bool) : (missing r ts).length+credited (around s ++ opposites s) (entries ts) =
      cost n (positive s).length := by
  have d := demo s
  have e : Numbering.hits (HistoryBranchSize.sample s) ⊆ Numbering.hits ts := by
    intro x m
    rwa [singleAt d m]
  have f : Numbering.hits ts ⊆ Numbering.hits (HistoryBranchSize.sample s) :=
    fun x m => by rw [a x m]; exact d.1
  have h : (around s ++ opposites s).Nodup := by
    refine List.nodup_append.mpr ⟨aroundOnce s,(once n).filter _,?_⟩
    rintro x m _ q rfl
    exact disjoint m ((opp _ _).mp q)
  rw [← (HistoryBranchSize.law d).2 r,
    sameSize (HistoryBranchAugment.unique _ _) h (fun _ => upper d)]
  apply discount h (HistoryBranchAugment.unique _ _)
  intro t
  rw [membership,← upper d,membership]
  refine ⟨fun ⟨m,z⟩ => ⟨⟨grows f e m,?_⟩,z⟩,fun ⟨⟨m,_⟩,z⟩ => ⟨grows e f m,z⟩⟩
  intro w
  apply z
  rw [d.2 _ w]
  exact Numbering.included p

#print axioms discount
#print axioms updates
#print axioms creditedLaw
end HistoryBranchSavings
end Envelope
