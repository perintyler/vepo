import BranchTrialsLaw
namespace Envelope
namespace HistoryBranchPool
open HistoryBranchPair HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

abbrev Pattern (n : Nat) := Fin n → Bool
variable {n : Nat} {s t g : Pattern n} {groups : List (Pattern n)} {i : Fin n}

def passes (s g : Pattern n) := ∀ j, g j=true → ¬reports s j

def clean (s g : Pattern n) :=
  (List.finRange n).all fun i => !(g i && s i)

theorem correct (s g : Pattern n) :
    clean s g=true ↔ passes s g := by
  simp [clean,passes,HistoryBranchPair.read]
  grind

theorem zeros (s g : Pattern n) :
    clean s g=true ↔ ∀ i, g i=true → s i=false := by
  simp [correct,passes,HistoryBranchPair.read]

def toggled (s : Pattern n) (i : Fin n) (j : Fin n) :=
  if j=i then !(s j) else s j

def Isolates (s g : Pattern n) (i : Fin n) :=
  g i=true ∧ ∀ j, g j=true → s j=true → j=i

theorem sameElsewhere (p : g i=false) :
    clean (toggled s i) g=clean s g := by
  apply Bool.eq_iff_iff.mpr
  rw [zeros,zeros]
  have a : ∀ j, g j=true → toggled s i j=s j := by
    intro j e
    have h : j≠i := by intro m;subst j;rw [p] at e; contradiction
    simp [toggled,h]
  exact ⟨fun h j b => (a j b).symm.trans (h j b), fun h j b => (a j b).trans (h j b)⟩

theorem required (p : clean (toggled s i) g≠clean s g) : Isolates s g i := by
  refine ⟨by cases e : g i; exact False.elim (p (sameElsewhere e));rfl,?_⟩
  intro j b d
  apply Classical.byContradiction
  intro m
  have z : toggled s i j=true := by simp [toggled,m,d]
  have h : clean s g=false := Bool.eq_false_iff.mpr fun e =>
    Ne.symm Bool.false_ne_true (d.symm.trans ((zeros _ _).mp e j b))
  have t : clean (toggled s i) g=false := Bool.eq_false_iff.mpr fun e =>
    Ne.symm Bool.false_ne_true (z.symm.trans ((zeros _ _).mp e j b))
  exact p (t.trans h.symm)

#print axioms correct
#print axioms zeros
#print axioms sameElsewhere
#print axioms required
end HistoryBranchPool
end Envelope
