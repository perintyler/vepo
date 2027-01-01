import BranchTiny
namespace Envelope
namespace HistoryBranchLocal
open HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

def layer (s t : Pattern n) (i : Fin n) :=
  (List.finRange n).flatMap fun j =>
    if countOn s [i,j]=countOn t [i,j] then links i j else []

def panel (s t : Pattern n) := (List.finRange n).flatMap (layer s t)

def Pinned (s t u : Pattern n) :=
  ∀ i j, countOn s [i,j]=countOn t [i,j] → countOn s [i,j]=countOn u [i,j]

theorem member : w∈panel s t ↔
    ∃ i j, countOn s [i,j]=countOn t [i,j] ∧ w∈links i j := by
  simp only [panel,layer,List.mem_flatMap,List.mem_finRange,true_and]
  apply exists_congr
  intro i
  apply exists_congr
  intro j
  split <;> simp_all

theorem legal (s t : Pattern n) : LegalList n (panel s t) := by
  intro w m
  obtain ⟨i,j,_,u⟩ := member.mp m
  simp [links] at u
  rcases u with rfl|rfl <;> exact permitted _ _

theorem panelLaw (c : Channel f) :
    EqualOn f s u (panel s t) ↔ Pinned s t u := by
  constructor
  · intro e i j p
    exact readCount c fun w m => e _ (member.mpr ⟨i,j,p,m⟩)
  intro h w m
  obtain ⟨i,j,p,b⟩ := member.mp m
  exact hideCount c (h i j p) _ b

theorem fixed (h : Pinned s t u) (p : s i=t i) : u i=s i := by
  have a := h i i (by cases e : t i <;> simp [countOn,p,e])
  cases b : s i <;> cases d : u i <;> simp_all [countOn]

theorem opposite (h : Pinned s t u) (a : s i≠t i) (b : s j≠t j) (d : s i≠s j) :
    u i≠u j := by
  have z (v : Pattern n) (p : v i≠v j) : countOn v [i,j]=1 := by
    cases e : v i <;> cases q : v j <;> simp_all [countOn]
  have e := h i j ((z s d).trans (z t (by cases e : s i <;> cases f : s j <;> simp_all)).symm)
  rw [z s d] at e
  intro p
  cases q : u j <;> simp [countOn,p,q] at e

#print axioms member
#print axioms legal
#print axioms panelLaw
#print axioms fixed
#print axioms opposite
end HistoryBranchLocal
end Envelope
