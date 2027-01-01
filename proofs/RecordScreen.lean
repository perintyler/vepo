import RecordGroup
namespace CutModel
namespace Parity
open Records

def Flat (f : Energy) := ∀ x, f x%2=f Flow.probe%2
def Screen (f : Energy) := (∀ i, f (pulse i)%2=f Flow.probe%2) ∧
  ∀ i j, i<j → f (hi (pulse i) (pulse j))%2=f Flow.probe%2

def Even (ts : List Factor) := ∀ p∈basis ts, weight ts p%2=0

theorem entry (fs : List File) (p : Pair) (m : p∈basis (factors fs)) (d : p.1<p.2) :
    diff p (price fs)=weight (factors fs) p := by
  have a := isolate p d (basis (factors fs)) (monomial (factors fs)) (distinct _) (sorted fs)
  rw [ite_eq_left m] at a
  have t : delta (monomial (factors fs) p)=weight (factors fs) p := by
    simp [delta,monomial]
  rw [t] at a
  simp only [diff] at a ⊢
  rw [factorLaw fs (hi _ _),factorLaw fs (lo _ _),factorLaw fs (pulse p.1),
    factorLaw fs (pulse p.2)]
  omega

theorem screen {fs : List File} (a : Screen (price fs)) : Even (factors fs) := by
  rintro ⟨i,j⟩ m
  have h : i≤j := sorted fs (i,j) m
  have b := a.1 i
  rcases Nat.eq_or_lt_of_le h with rfl|d
  · have t := factorLaw fs (pulse i)
    rw [zero _ (basis (factors fs)) _ (distinct _),ite_eq_left m] at t
    omega
  have e : lo (pulse i) (pulse j)=Flow.probe := by
    funext k
    simp [lo,pulse,Flow.probe]
    omega
  have z := entry fs (i,j) m d
  simp only [diff,e] at z
  have := a.1 j
  have f := a.2 i j d
  omega

#print axioms screen
end Parity
end CutModel
