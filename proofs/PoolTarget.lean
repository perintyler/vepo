import PoolFlip
namespace Envelope
namespace HistoryBranchPool
open HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}

def profile (groups : List (Pattern n)) (s : Pattern n) := groups.map (clean s)

def Local (groups : List (Pattern n)) (s : Pattern n) :=
  ∀ i, profile groups (toggled s i)≠profile groups s

def Recognizes (groups : List (Pattern n)) (s : Pattern n) :=
  ∀ t, profile groups t=profile groups s → t=s

def Covers (groups : List (Pattern n)) (s : Pattern n) :=
  ∀ i, ∃ g∈groups, Isolates s g i

theorem localTest (h : Recognizes groups s) : Local groups s := by
  intro i a
  have p := congrFun (h _ a) i
  simp [toggled] at p

theorem need (a : Local groups s) : Covers groups s := by
  intro i
  apply Classical.byContradiction
  intro p
  apply a i
  apply List.map_inj_left.mpr
  intro g m
  exact Classical.byContradiction fun r => p ⟨g,m,required r⟩

theorem forces (a : Covers groups s) (e : profile groups t=profile groups s)
    (b : s i=false) : t i=false := by
  obtain ⟨g,m,u,v⟩ := a i
  apply (zeros t g).mp _ i u
  rw [List.map_inj_left.mp e g m,zeros]
  intro j w
  exact Bool.eq_false_iff.mpr fun h => by
    have j' := v j w h
    subst j;rw [b] at h;cases h

theorem sufficient (a : Covers groups s) : Recognizes groups s := by
  intro t e
  funext i
  cases b : s i
  · exact forces a e b
  obtain ⟨g,m,u,v⟩ := a i
  cases d : t i
  · have h : clean t g=true := by
      apply (zeros _ _).mpr
      intro j w
      cases f : s j
      · exact forces a e f
      rw [v j w f,d]
    rw [List.map_inj_left.mp e g m] at h
    have := (zeros _ _).mp h i u
    exact this.symm.trans b
  rfl

theorem criterion : Recognizes groups s ↔ Covers groups s :=
  ⟨fun h => need (localTest h),sufficient⟩

theorem singleChanges : Local groups s ↔ Recognizes groups s :=
  ⟨fun h => sufficient (need h),localTest⟩

#print axioms localTest
#print axioms need
#print axioms forces
#print axioms sufficient
#print axioms criterion
#print axioms singleChanges
end HistoryBranchPool
end Envelope
