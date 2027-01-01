import CutResidual
namespace CutModel
namespace Residue
open Flow

variable {s : Seen} {es fs : Edges} {e : Arc}

theorem picked (a : pick s es=some (e,fs)) : ∀ f, f∈es ↔ f=e ∨ f∈fs := by
  induction es generalizing fs with
  | nil => simp [pick] at a
  | cons g gs ih =>
    rw [pick] at a
    split at a
    · cases a
      simp
    obtain ⟨⟨q,rs⟩,p,r⟩ := Option.map_eq_some_iff.mp a
    cases r
    intro f
    simp [ih p,or_left_comm]

def seen (s : Seen) : RegionSet := fun i => s i=true

theorem quiet (a : pick s es=none) : Closed es (seen s) := by
  induction es with
  | nil => simp [Closed]
  | cons e es ih =>
    rw [pick] at a
    split at a
    · contradiction
    rename_i u
    intro f m p h
    rcases List.mem_cons.mp m with rfl|r
    · unfold seen at *
      simp [crosses,p,h] at u
      exact u
    exact ih (Option.map_eq_none_iff.mp a) f r p h

def flood (s : Seen) (es : Edges) : Seen :=
  match _a : pick s es with
  | none => s
  | some (e,fs) => flood (mark s e.b) fs
termination_by es.length
decreasing_by have := (takeOne _a).2.1; omega

theorem floodLaw (s : Seen) (es : Edges) :
    (∀ i, seen s i → seen (flood s es) i) ∧ Closed es (seen (flood s es)) ∧
    ∀ U, Closed es U → (∀ i, seen s i → U i) → ∀ i, seen (flood s es) i → U i := by
  rw [flood]
  split
  · rename_i a
    exact ⟨fun _ h => h,quiet a,fun _ _ h => h⟩
  rename_i e fs a
  obtain ⟨m,c,l⟩ := floodLaw (mark s e.b) fs
  refine ⟨fun i h => m i (by unfold seen mark;split; rfl; exact h),?_,?_⟩
  · intro f t p h
    rcases (picked a f).mp t with rfl|z
    · exact m _ (by simp [seen,mark])
    exact c f z p h
  intro U h b
  apply l U
  · exact fun f t => h f ((picked a f).mpr (.inr t))
  intro i r
  unfold seen mark at r
  split at r
  · rename_i q
    subst i
    have u := (takeOne a).1
    simp [crosses] at u
    exact h _ ((picked a _).mpr (.inl rfl)) u.2 (b _ u.1.1)
  exact b i r
termination_by es.length
decreasing_by
  rename_i heq
  have := (takeOne heq).2.1
  omega

#print axioms floodLaw
end Residue
end CutModel
