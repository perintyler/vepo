import BoundedLaw
namespace Envelope
namespace Length
open Copies
variable {I : Nat → Prop} {H G : Row} {E : Extension} {B d k m i j n : Nat} {w : Word}
def tally (w : Word) (j : Nat) := (w.filter (fun x => x<j)).length

def mass (k : Nat) : Nat → Nat
  | 0 => 0
  | n+1 => mass k n + (1 + k*mass k n)

def Forced (k d : Nat) (w : Word) :=
  ∀ j, j<d → k*tally w j < w.count j

theorem tallySucc (w : Word) (j : Nat) :
    tally w (j+1) = tally w j + w.count j := by
  induction w with
  | nil => simp [tally]
  | cons x w ih =>
    unfold tally at *
    simp only [List.filter_cons,List.count_cons,beq_iff_eq]
    split <;> split <;> split <;> simp_all only [decide_eq_true_eq,List.length_cons] <;> omega

theorem tallyAll (o : Over (· < d) w) : tally w d = w.length := by
  unfold tally
  rw [List.filter_eq_self.mpr (fun x m => decide_eq_true (o x m))]

theorem forcedSize (h : Forced k d w) : mass k d ≤ w.length := by
  have aux (n : Nat) (l : n ≤ d) : mass k n ≤ tally w n := by
    induction n with
    | zero => simp [mass]
    | succ n ih =>
      rw [mass,tallySucc]
      have a := ih (by omega)
      have := Nat.mul_le_mul_left k a
      have := h n l
      omega
  exact Nat.le_trans (aux d (Nat.le_refl _)) (List.length_filter_le ..)

theorem level (k d : Nat) : 1 + k * mass k d = (k+1)^d := by
  induction d with
  | zero => simp [mass]
  | succ d ih =>
    rw [mass,Nat.pow_succ,← ih]
    grind

theorem powerMass (d : Nat) : mass 1 d + 1 = 2^d := by
  simpa [Nat.add_comm] using level 1 d

theorem growMass (k d : Nat) : d ≤ mass k d := by
  induction d with
  | zero => simp
  | succ d ih => rw [mass];omega

def seed (k : Nat) : Nat → Word
  | 0 => []
  | d+1 => seed k d ++ List.replicate (1 + k * mass k d) d

theorem seedSize (k d : Nat) : (seed k d).length = mass k d := by
  induction d with
  | zero => rfl
  | succ d ih => simp [seed,ih,mass]

theorem seedOver (k d : Nat) : Over (· < d) (seed k d) := by
  induction d with
  | zero => simp [seed,Over]
  | succ d ih =>
    intro x m
    rcases List.mem_append.mp m with l|r
    · exact Nat.lt_succ_of_lt (ih x l)
    exact (List.mem_replicate.mp r).2.symm ▸ Nat.lt_succ_self _

#print axioms forcedSize
#print axioms powerMass
end Length
end Envelope
