import MixTable
namespace Envelope
namespace Mixture
open Cells Copies
variable {I : Nat → Prop} {H G A : Row} {j x n m p q B : Nat} {w : Word}
open Winners Guarded
variable {T U : Table} {ids ts : Word} {f : Query} {d : Nat}

def diff (a b : Nat) := (a-b)+(b-a)

theorem oneDiff {a b : Nat} (c : p.Coprime q) :
    (p+q) ∣ p*a+q*b ↔ (p+q) ∣ diff a b := by
  have h (u v x y : Nat) (z : u.Coprime v) (l : y≤x) :
      (u+v) ∣ u*x+v*y ↔ (u+v) ∣ (x-y) := by
    have e : (u+v).Coprime u := by
      rw [Nat.coprime_iff_gcd_eq_one,Nat.add_comm,Nat.gcd_add_self_left]
      exact z.symm
    have m : u*x+v*y = u*(x-y)+(u+v)*y := by
      rw [Nat.add_mul,← Nat.add_assoc,← Nat.mul_add,Nat.sub_add_cancel l]
    rw [m,← Nat.dvd_add_iff_left (Nat.dvd_mul_right (u+v) y)]
    exact ⟨e.dvd_of_dvd_mul_left,fun t => Nat.dvd_mul_left_of_dvd t _⟩
  unfold diff
  rcases Nat.le_total b a with l|l
  · rw [Nat.sub_eq_zero_of_le l,Nat.add_zero]
    exact h p q a b c l
  rw [Nat.sub_eq_zero_of_le l,Nat.zero_add,Nat.add_comm p q,Nat.add_comm (p*a)]
  exact h q p b a c.symm l

def gaps (f : Query) (T U : Table) (ids ts : Word) :=
  ts.flatMap fun j => (activeInputs f T ids ts j).map fun x =>
    diff ((T x j).getD 0) ((U x j).getD 0)

def stepSize (f : Query) (T U : Table) (ids ts : Word) :=
  (gaps f T U ids ts).foldr Nat.gcd 0

theorem aggregate (ys : Word) : d ∣ ys.foldr Nat.gcd 0 ↔ ∀ x ∈ ys, d ∣ x := by
  induction ys with
  | nil => simp
  | cons x xs ih =>
    rw [List.foldr_cons,List.forall_mem_cons,← ih]
    exact ⟨fun h => ⟨Nat.dvd_trans h (Nat.gcd_dvd_left ..),
      Nat.dvd_trans h (Nat.gcd_dvd_right ..)⟩,fun ⟨l,r⟩ => Nat.dvd_gcd l r⟩

theorem screen (a : p.Coprime q) :
    test f T U ids ts p q = true ↔ (p+q) ∣ stepSize f T U ids ts := by
  simp only [test,List.all_eq_true,beq_iff_eq,← Nat.dvd_iff_mod_eq_zero,oneDiff a,
    stepSize,aggregate,gaps,List.forall_mem_flatMap,List.forall_mem_map]

theorem characterization (c : Correct f) (h : Valid H I T) (g : Valid G I U)
    (r : Listed I H ids ts) (u : Bound I H B) (v : Bound I G B)
    (t : Substitutable I H G) (l : 0<p+q) (a : p.Coprime q) :
    (∃ A, Bound I A B ∧ Above I p q H G A ∧ Substitutable I H A) ↔
    (p+q) ∣ stepSize f T U ids ts := by
  rw [existence u v t l,← testLaw c h g r ((Duel.history u v).mp t).2,screen a]

#print axioms characterization
end Mixture
end Envelope
