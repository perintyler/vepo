import BranchSymbolImpact
namespace Envelope
namespace HistoryBranchSymbols
open HistoryBranchJoint HistoryBranchTest HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

open Cache Cache.Residence

variable {ws : List Word}

def give (s : Pattern n) (w : Word) : List (Option (Fin n)) :=
  let l := (selected s w).map some
  if l.length < w.count (n+3) then none::l else if l.length=w.count (n+3) then l else []

theorem within (s : Pattern n) (w : Word) :
    (give s w).length≤w.count (n+3) := by
  unfold give
  dsimp only
  split
  · rw [List.length_cons]; omega
  split <;> simp_all

theorem supports (o : Over (HistoryBranchClass.allowed n) w) (h : Impact s w i) :
    category s i∈give s w := by
  have a := expense o h
  have b := seen o h
  simp only [give,List.length_map,category]
  cases p : s i
  · simp [p] at a
    simp [show (selected s w).length<w.count (n+3) by omega]
  have u := membership.mpr ⟨p,b⟩
  simp [p] at a
  split
  · simp [u]
  split
  · simp [u]
  omega

def Neighbors (s : Pattern n) (ws : List Word) :=
  ∀ i, ∃ w∈ws, Impact s w i

theorem necessary (h : Identifies answer s ws) : Neighbors s ws := by
  intro i
  apply Classical.byContradiction
  intro b
  have a := h (toggled s i) fun w m => Classical.byContradiction fun p => b ⟨w,m,p⟩
  have := congrFun a i
  simp [toggled] at this

theorem tipBudget (s : Pattern n) (ws : List Word) :
    (ws.flatMap (give s)).length≤ws.flatten.count (n+3) := by
  induction ws with
  | nil => exact Nat.le_refl _
  | cons w ws ih =>
    rw [List.flatMap_cons,List.length_append,List.flatten_cons,List.count_append]
    exact Nat.add_le_add (within s w) ih

theorem paid (o : LegalList n ws) (h : Neighbors s ws) :
    (codes s).length≤ws.flatten.count (n+3) := by
  have r : codes s ⊆ ws.flatMap (give s) := by
    intro x m
    obtain ⟨j,_,rfl⟩ := Numbering.image.mp m
    obtain ⟨w,p,u⟩ := h j
    exact List.mem_flatMap.mpr ⟨w,p,supports (o _ p) u⟩
  exact Nat.le_trans ((show (codes s).Nodup from Holding.unique _).length_le_of_subset r)
    (tipBudget s ws)

#print axioms within
#print axioms supports
#print axioms necessary
#print axioms tipBudget
#print axioms paid
end HistoryBranchSymbols
end Envelope
