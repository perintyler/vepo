import BinarySharp
namespace Envelope
namespace Support
open Copies Binary Winners
variable {H G : Row} {I : Nat → Prop} {w v s ids ls rs : Word}
  {i j x n k B : Nat} {T U : Table}

abbrev Test := Word → Nat → Bool

def peel (t : Test) : Nat → Word → Word
  | 0,s => s
  | n+1,s => peel t n (s.filter (t s))

variable {t : Test}

theorem inside (t : Test) (n : Nat) (s : Word) : (peel t n s).Sublist s := by
  induction n generalizing s with
  | zero => exact List.Sublist.refl _
  | succ n ih => exact (ih _).trans List.filter_sublist

theorem stay (e : ∀ x ∈ s, t s x = true) (n : Nat) : peel t n s = s := by
  induction n with
  | zero => rfl
  | succ n ih => rw [peel,List.filter_eq_self.mpr e,ih]

theorem settled (t : Test) (l : s.length ≤ n) :
    ∀ x ∈ peel t n s, t (peel t n s) x = true := by
  induction n generalizing s with
  | zero =>
    have e : s=[] := List.eq_nil_of_length_eq_zero (by omega)
    simp [peel,e]
  | succ n ih =>
    by_cases h : (s.filter (t s)).length ≤ n
    · exact ih h
    have := List.length_filter_le (t s) s
    have e := List.length_filter_eq_length_iff.mp
      (show (s.filter (t s)).length = s.length by omega)
    rw [stay e];exact e

theorem survives (a : w ⊆ s) (f : ∀ v : Word, w ⊆ v → v ⊆ s → ∀ x ∈ w, t v x = true)
    (n : Nat) : w ⊆ peel t n s := by
  induction n generalizing s with
  | zero => exact a
  | succ n ih =>
    have e : s.filter (t s) ⊆ s := List.filter_sublist.subset
    exact ih (fun _ m => List.mem_filter.mpr ⟨a m,f s a (fun _ u => u) _ m⟩)
      (fun v h z => f v h (z.trans e))

def mixed (s : Word) := s.any fun x => s.any fun y => x != y

theorem mixedIff : mixed s = true ↔ Mixed s := by simp [mixed,Mixed]

theorem mixedUp (h : Mixed w) (q : w ⊆ s) : Mixed s := by
  obtain ⟨x,a,y,b,e⟩ := h
  exact ⟨x,q a,y,q b,e⟩

#print axioms settled
#print axioms survives

end Support
end Envelope
