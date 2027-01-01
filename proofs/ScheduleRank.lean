import ScheduleBasis
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

noncomputable def chosen (fs : List (Feature X)) := Classical.choose (basis fs)
noncomputable def rank (fs : List (Feature X)) := (chosen fs).length

theorem choiceLaw (fs : List (Feature X)) :
    free (chosen fs) ∧ covers (chosen fs) fs ∧ covers fs (chosen fs) ∧ rank fs≤fs.length :=
  Classical.choose_spec (basis fs)

theorem price : (∃ us, covers us fs ∧ us.length≤k) ↔ rank fs≤k := by
  obtain ⟨u,v,w,_⟩ := choiceLaw fs
  constructor
  · rintro ⟨vs,m,l⟩
    exact Nat.le_trans (lower u (chain m w)) l
  exact fun h => ⟨_,v,h⟩

theorem monotone (h : covers fs gs) : rank gs≤rank fs :=
  price.mp ⟨_,chain (choiceLaw fs).2.1 h,Nat.le_refl _⟩

theorem same (h : covers fs gs) (v : covers gs fs) : rank fs=rank gs :=
  Nat.le_antisymm (monotone v) (monotone h)

theorem full : rank fs=fs.length ↔ free fs := by
  constructor
  · induction fs with
    | nil => exact fun _ => trivial
    | cons f fs ih =>
      intro h
      have v : rank (f::fs)≤rank fs+1 :=
        price.mp ⟨_,both (self [f]) (choiceLaw fs).2.1,Nat.le_refl _⟩
      have u := (choiceLaw fs).2.2.2
      rw [List.length_cons] at h
      refine ⟨?_,ih (by omega)⟩
      intro p
      have m : covers fs (f::fs) := by
        intro g a
        rcases List.mem_cons.mp a with rfl|e
        · exact p
        exact .feature e
      have := monotone m
      omega
  intro v
  exact Nat.le_antisymm (choiceLaw fs).2.2.2 (lower v (choiceLaw fs).2.1)

theorem disjoint (h : free (fs++gs)) (a : Span fs f) (b : Span gs f) : f=(fun _ => 0) := by
  induction fs generalizing f with
  | nil =>
    funext x
    exact Classical.byContradiction fun e => by obtain ⟨_,m,_⟩ := nonzero a e;cases m
  | cons g fs ih =>
    by_cases w : Span fs f
    · exact ih h.2 w b
    have u : covers (fs++gs) (f::fs) := by
      intro t m
      rcases List.mem_cons.mp m with rfl|p
      · exact pass (includeAll (fun _ l => List.mem_append_right _ l)) b
      exact .feature (List.mem_append_left _ p)
    exact False.elim (h.1 (pass u (recover a w)))

#print axioms full
#print axioms disjoint
end Schedule
end Shared
