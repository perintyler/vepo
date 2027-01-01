import RecordReduce
namespace CutModel
namespace Alignment
open Records

def full : Word := [some 0,some 2,none,none,some 4,some 3,none,none,some 1]

theorem exact (t w : Word) : score t w=w.length ↔ w.Sublist t := by
  obtain ⟨z,⟨a,b⟩,e⟩ := achieve t w
  constructor
  · intro h
    rw [← b.eq_of_length (e.trans h)]
    exact a
  intro h
  have u := bound _ _ _ ⟨h,List.Sublist.refl w⟩
  have := b.length_le
  omega

theorem lower (t : Word) (h : ∀ w∈sources, score t w=score full w) : 9≤t.length := by
  have a := (exact t (text false false)).mp
    ((h _ (by decide)).trans ((exact ..).mpr (by decide)))
  have b := (exact t (text true true)).mp
    ((h _ (by decide)).trans ((exact ..).mpr (by decide)))
  let p : Letter → Bool := fun c => c==some 0 || c==some 1
  let q : Letter → Bool := fun c => !p c
  have u : 2≤(t.filter p).length := (a.filter p).length_le
  have v : 7≤(t.filter q).length := (b.filter q).length_le
  have f (xs : Word) : (xs.filter p).length+(xs.filter q).length=xs.length := by
    unfold q
    induction xs with
    | nil => rfl
    | cons x xs ih => cases e : p x <;> simp [e] <;> omega
  have := f t
  omega

#print axioms lower
end Alignment
end CutModel
