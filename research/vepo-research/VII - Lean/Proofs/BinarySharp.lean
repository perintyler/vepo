import BinaryRace
namespace Envelope
namespace Binary
open Copies Length Competition
variable {H G : Row} {I : Nat → Prop} {w v s : Word} {i j x n p q d B : Nat}

def needSize (p d : Nat) := d+p*(d-p)

theorem grow (p d : Nat) :
    needSize p (d+1) = needSize p d + (if d<p then 1 else p+1) := by
  unfold needSize
  split
  · rw [show d+1-p=0 by omega,show d-p=0 by omega];simp
  rw [show d+1-p=d-p+1 by omega,Nat.mul_succ]
  omega

theorem floorSize (h : Need p d w) (l : p≤d) : needSize p d ≤ w.length := by
  have ge : p ≤ tally w p := by
    suffices f : ∀ n, n≤p → n ≤ tally w n from f _ (Nat.le_refl _)
    intro n
    induction n with
    | zero => simp
    | succ n ih =>
      intro a
      have := h n (by omega)
      have := ih (by omega)
      rw [tallySucc];omega
  have f (n : Nat) (r : n≤d) : needSize p n ≤ tally w n := by
    induction n with
    | zero => simp [needSize]
    | succ n ih =>
      have := ih (by omega)
      have e := h n r
      rw [grow,tallySucc]
      split <;> split at e <;> omega
  exact Nat.le_trans (f d (Nat.le_refl _)) (List.length_filter_le ..)

def sample (p : Nat) : Nat → Word
  | 0 => []
  | d+1 => sample p d ++ List.replicate (if d<p then 1 else p+1) d

theorem sampleData (p d : Nat) : Over (· < d) (sample p d) ∧
    (sample p d).length = needSize p d ∧
    ∀ x, x<d → (sample p d).count x = if x<p then 1 else p+1 := by
  induction d with
  | zero => simp [sample,Over,needSize]
  | succ d ih =>
    rw [sample]
    refine ⟨?_,by simp [ih.2.1,grow],?_⟩
    · intro x m
      rcases List.mem_append.mp m with t|t
      · exact Nat.lt_succ_of_lt (ih.1 x t)
      exact (List.mem_replicate.mp t).2.symm ▸ Nat.lt_succ_self _
    intro x a
    rw [List.count_append,List.count_replicate]
    by_cases e : d=x
    · subst x
      have z : d ∉ sample p d := fun m => Nat.lt_irrefl _ (ih.1 _ m)
      simp [List.count_eq_zero_of_not_mem z]
    simp [ih.2.2 x (by omega),e]

theorem sampleNeed (l : p≤d) : Need p d (sample p d) := by
  have f := (sampleData p d).2.2
  have t (n : Nat) (r : n≤p) : tally (sample p d) n = n := by
    induction n with
    | zero => simp [tally]
    | succ n ih =>
      rw [tallySucc,ih (by omega),f n (by omega),ite_eq_left (show n<p by omega)]
  intro x a
  rw [f x a,t p (Nat.le_refl _)]
  split <;> omega

theorem critical (l : 2 ≤ d) (u : p≤d) :
    ExactTo (· < d) (table p d true) (table p d false) n ↔ n < needSize p d := by
  rw [deletion,retainedTo]
  constructor
  · intro h
    obtain ⟨o,a,_⟩ := sampleData p d
    exact Nat.lt_of_not_ge fun t => h _ o (by omega) _ (wins l o (sampleNeed u)) rfl
  rintro z v o r i t rfl
  have := floorSize (necessary o t) u
  omega

theorem optimal (l : 2 ≤ d) (u : p≤d) :
    SameTo (· < d) (table p d true) (table p d false) n ↔ n < needSize p d := by
  constructor
  · intro h
    by_cases a : 2 ≤ n
    · exact (critical l u).mp ((boundedLaw (bounded p d _) (bounded p d _) a).mp h).2
    unfold needSize;omega
  intro e
  refine sufficesTo ?_ ((critical l u).mpr e)
  rw [deletion]
  intro x y _ iy
  exact ⟨fun ⟨k,t⟩ => ⟨k,by omega,t⟩,fun ⟨k,t⟩ => ⟨k,t.2⟩⟩

theorem sharp (l : 2 ≤ d) :
    SameTo (· < d) (table (d/2) d true) (table (d/2) d false) n ↔ n < limit d := by
  rw [optimal l (by omega),needSize,balanced]

#print axioms critical
#print axioms sharp

end Binary
end Envelope
