import PoolSupportLaw
namespace Envelope
namespace HistoryBranchWord
open HistoryBranches HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat}

def sites : List (Fin n) → Word
  | [] => [n+3]
  | q::l => (q.val+2)::sites l

theorem mem : x∈sites qs ↔ x=n+3 ∨ ∃ q∈qs, x=q.val+2 := by
  induction qs with
  | nil => simp [sites]
  | cons q l ih => simp only [sites,List.mem_cons,ih];grind

theorem simple (p : qs.Nodup) : (sites qs).Nodup := by
  induction qs with
  | nil => simp [sites]
  | cons q l ih =>
    obtain ⟨a,b⟩ := List.nodup_cons.mp p
    refine List.nodup_cons.mpr ⟨?_,ih b⟩
    intro e
    rcases mem.mp e with r|⟨i,h,z⟩
    · omega
    exact a ((show i=q from Fin.ext (by omega)) ▸ h)

theorem visibleSites (qs : List (Fin n)) :
    Over (fun x => visible n x ∨ (attach n).fresh x) (sites qs) := by
  intro z h
  rcases mem.mp h with rfl|⟨j,_,rfl⟩
  · exact .inr (.inr rfl)
  exact .inl (leaf j)

theorem unchanged (s : Pattern n) (p : qs.Nodup) :
    maxima (row2 s) (sites qs)=sites qs := by
  classical
  unfold maxima
  rw [Leaves.noDup (simple p)]
  apply List.filter_eq_self.mpr
  intro y b
  apply decide_eq_true
  rintro x a d ⟨_,r⟩
  rcases mem.mp a with rfl|⟨i,_,rfl⟩
  · rcases mem.mp b with rfl|⟨j,_,rfl⟩
    · contradiction
    have := ends r (leaf j)
    omega
  have t := HistoryBranchPair.fromOld (leaf i) r
  have := ((graph s).bound.2 _ _ _ t).2
  rcases mem.mp b with rfl|⟨j,_,rfl⟩
  · omega
  rcases paths t.2 with l|⟨l,_⟩|l
  · omega
  · have := HistoryBranches.two l;omega
  omega

#print axioms mem
#print axioms simple
#print axioms visibleSites
#print axioms unchanged
end HistoryBranchWord
end Envelope
