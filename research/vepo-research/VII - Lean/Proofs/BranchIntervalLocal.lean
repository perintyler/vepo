import BranchInterval
namespace Envelope
namespace HistoryBranchLocal
open HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

theorem belowOr (s t : Pattern n) :
    Below s t ∨ Below t s ∨ Swap s t := by
  have h (x y : Pattern n) (p : ¬Below x y) : ∃ i, x i=true ∧ y i=false := by
    apply Classical.byContradiction
    intro z
    exact p fun i a => by cases b : y i; exact False.elim (z ⟨i,a,b⟩);rfl
  by_cases a : Below s t
  · exact .inl a
  by_cases b : Below t s
  · exact .inr (.inl b)
  obtain ⟨i,x,y⟩ := h _ _ b
  exact .inr (.inr ⟨h _ _ a,i,y,x⟩)

theorem towards (a : Below s t) (d : s i≠t i) :
    Below s (toggled s i) ∧ Below (toggled s i) t ∧
    Below s (toggled t i) ∧ Below (toggled t i) t := by
  have e := a i
  have z : s i=false ∧ t i=true := by grind
  simp only [Below,toggled]
  unfold Below at a
  grind

theorem sufficient (c : Convex f) (a : ∀ t, Required s t → A t) :
    Adequate f s A := by
  intro ws l h t e
  rcases belowOr s t with b|b|b
  · funext i
    apply Classical.byContradiction
    intro d
    obtain ⟨p,q,_⟩ := towards b (Ne.symm d)
    have z := h _ (a _ (.inl ⟨i,rfl⟩)) fun w m => c w (l w m) _ _ _ p q (e w m)
    have := congrFun z i
    simp [toggled] at this
  · funext i
    apply Classical.byContradiction
    intro d
    obtain ⟨_,_,p,q⟩ := towards b d
    have z := h _ (a _ (.inl ⟨i,rfl⟩)) fun w m =>
      (e w m).trans (c w (l w m) _ _ _ p q (e w m).symm)
    have := congrFun z i
    simp [toggled] at this
  exact h t (a t (.inr b)) e

theorem ne (a : Required s t) : t≠s := by
  rintro rfl
  rcases a with ⟨i,p⟩|⟨⟨i,x,y⟩,_⟩
  · have := congrFun p i
    simp [toggled] at this
  rw [x] at y
  contradiction

#print axioms belowOr
#print axioms towards
#print axioms sufficient
#print axioms ne
end HistoryBranchLocal
end Envelope
