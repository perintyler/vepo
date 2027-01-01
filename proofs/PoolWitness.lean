import PoolCache
namespace Envelope
namespace HistoryBranchSupport
open HistoryBranchPool HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}
variable {ts : List (List (Event (Pattern n) E))} {x y : Pattern n}

def Dominates (s x : Pattern n) (i : Fin n) :=
  ∀ j, j≠i → s j=true → x j=true

def Supported (ts : List (List (Event (Pattern n) E))) :=
  ∀ s∈Numbering.hits ts, ∀ i,
    ∃ x∈Numbering.hits ts, toggled x i∈entries ts ∧ Dominates s x i

def Universal (ts : List (List (Event (Pattern n) E))) :=
  ∀ groups, Recode.Faithful (corpus ts) id (profile groups) → EnoughFor ts groups

theorem neighbor (p : Neighbors ts) : Supported ts :=
  fun s m i => ⟨s,m,p s m i,fun _ _ h => h⟩

theorem weaken (b : Dominates s x i) (h : Isolates x g i) : Isolates s g i := by
  refine ⟨h.1,fun j m e => ?_⟩
  by_cases d : j=i
  · exact d
  exact h.2 j m (b j d e)

theorem sufficient (p : Supported ts) : Universal ts := by
  intro gs r s h i
  obtain ⟨x,m,v,d⟩ := p s h i
  apply Classical.byContradiction
  intro no
  have e : profile gs (toggled x i) = profile gs x := by
    apply List.map_inj_left.mpr
    intro g a
    exact Classical.byContradiction fun b => no ⟨g,a,weaken d (required b)⟩
  have z : toggled x i=x := r.2 x (Numbering.hit.mp m) _
    (Numbering.got.mp v) e
  have b := congrFun z i
  simp [toggled] at b

#print axioms neighbor
#print axioms weaken
#print axioms sufficient
end HistoryBranchSupport
end Envelope
