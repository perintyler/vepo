import Std
namespace Transcript
variable {Q R A : Type}
inductive Tree (Q R A : Type) where
  | stop : A → Tree Q R A
  | ask : Q → (R → Tree Q R A) → Tree Q R A

def readout (f : Q → R) : Tree Q R A → A
  | .stop a => a
  | .ask q next => readout f (next (f q))

def trace (f : Q → R) : Tree Q R A → List Q
  | .stop _ => []
  | .ask q next => q :: trace f (next (f q))

theorem stable (f g : Q → R) (t : Tree Q R A)
    (h : ∀ q ∈ trace f t, f q=g q) : readout f t = readout g t := by
  induction t with
  | stop => rfl
  | ask q next ih =>
    rw [readout,readout,← h q (by simp [trace])]
    exact ih _ (fun _ m => h _ (List.mem_cons_of_mem _ m))

theorem cover {α : Type} (f : Q → R) (g : α → Q → R) (t : Tree Q R A)
    (S : List α) (tag : Q → α)
    (impact : ∀ q i, i ∈ S → f q ≠ g i q → tag q=i)
    (apart : ∀ i ∈ S, readout f t ≠ readout (g i) t) :
    S ⊆ (trace f t).map tag := by
  intro i e
  apply Classical.byContradiction
  intro z
  apply apart i e
  exact stable f (g i) t fun q m => Classical.byContradiction fun h =>
    z (List.mem_map.mpr ⟨q,m,impact q i e h⟩)

theorem count {α : Type} (f : Q → R) (g : α → Q → R) (t : Tree Q R A)
    (S : List α) (tag : Q → α) (d : S.Nodup)
    (impact : ∀ q i, i ∈ S → f q ≠ g i q → tag q=i)
    (apart : ∀ i ∈ S, readout f t ≠ readout (g i) t) :
    S.length ≤ (trace f t).length := by
  have h := d.length_le_of_subset (cover f g t S tag impact apart)
  rwa [List.length_map] at h

#print axioms count
end Transcript
