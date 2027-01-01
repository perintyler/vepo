import TripleFront
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Triples
variable {k n : Nat} {us : List Nat} {g : Energy}

variable {es : Graph} {A B e : SetList}

theorem spread {α β : Type} (xs : List α) (f : α → List β)
    (h : ∀ x, (f x).length≤n) : (xs.flatMap f).length≤xs.length*n := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    rw [List.flatMap_cons,List.length_append,List.length_cons,Nat.succ_mul]
    have := h x
    omega

theorem breadth (a : 0<k) (w : ∀ e∈es, e.length≤k) :
    (front es us n D).length≤k^n := by
  induction n generalizing D with
  | zero => rw [front];split <;> simp
  | succ n ih =>
    rw [front]
    split
    · exact Nat.pow_pos a
    rename_i e z
    have h := w e (List.mem_of_find?_eq_some z)
    rw [Nat.pow_succ,Nat.mul_comm]
    exact Nat.le_trans (spread _ _ (fun i => ih (D:=i::D)))
      (Nat.mul_le_mul_right _ (Nat.le_trans (List.length_filter_le ..) h))

def candidates (t : Word) (ss : List Site) (us : List Nat) (n : Nat) :=
  front (edges t ss) us n []

theorem count (t : Word) (ss : List Site) (us : List Nat) (n : Nat) :
    (candidates t ss us n).length≤3^n := by
  apply breadth (by decide)
  intro e p
  obtain ⟨_,_,_,_,_,_,_,_,rfl,_⟩ := edgesLaw.mp p
  exact Nat.le_refl _

theorem output (p : D∈candidates t ss us n) :
    D⊆us ∧ D.Nodup ∧ D.length≤n ∧ Quadratic (energy t ss) D := by
  obtain ⟨_,a,b,c,d⟩ := frontLaw (List.nil_subset _) (by simp) p
  exact ⟨a,b,by simpa using c,coverLaw.mp d⟩

theorem candidate (s : A⊆us) (b : A.length≤n) (q : Quadratic (energy t ss) A) :
    ∃ D∈candidates t ss us n, D⊆A :=
  below s (coverLaw.mpr q) (by simpa using b) (by simp) (List.nil_subset _)

#print axioms count
#print axioms candidate
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel
