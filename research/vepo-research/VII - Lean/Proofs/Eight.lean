import Reversal
namespace Occupancy
namespace Check

open Single

theorem later {T b : Nat} (p : Enough T b) {n : Nat} (l : b≤n) : Enough T n := by
  have t : 0<T := by
    by_cases e : T=0
    · subst T
      cases b <;> simp [Enough,Nat.pow_succ] at p
    · omega
  induction l with
  | refl => exact p
  | step _ ih =>
    unfold Enough at *
    rw [Nat.pow_succ,Nat.pow_succ,← Nat.mul_assoc]
    exact Nat.lt_of_le_of_lt (Nat.mul_le_mul_left _ (show T-1≤T by omega))
      (Nat.mul_lt_mul_of_pos_right ih t)

theorem universal {T b : Nat} (u : Enough T b) : Separates T b := by
  intro f g a c e i l w
  have t := recover a u i l w
  rw [e] at t
  exact t.symm.trans (recover c u i l w)

def two : Row
  | 2 => 4
  | _ => 0

def three : Row
  | 1 => 3
  | 2 | 3 => 1
  | _ => 0

theorem early {n : Nat} (p : n≤2) : ¬Separates 8 n := by
  have t : Valid 8 8 two := ⟨by intro i _; unfold two; split <;> decide,by decide +kernel⟩
  have s : Valid 8 8 three := ⟨by intro i _; unfold three; split <;> decide,by decide +kernel⟩
  have eq : forecast 8 8 three n=forecast 8 8 two n := by
    have e : n=0 ∨ n=1 ∨ n=2 := by omega
    rcases e with rfl|rfl|rfl <;> decide +kernel
  intro h
  have z := h _ _ s t eq 1 (by decide) (by decide)
  contradiction

theorem eight (b : Nat) : Separates 8 b ↔ 3≤b ∧ b≠5 := by
  constructor
  · intro h
    exact ⟨Nat.le_of_not_lt (fun l => early (by omega : b≤2) h),fun e => reversal.2.1 (e ▸ h)⟩
  · rintro ⟨l,u⟩
    by_cases z : 13≤b
    · exact universal (later (by unfold Enough; decide +kernel : Enough 8 13) z)
    have e : b=3 ∨ b=4 ∨ b=6 ∨ b=7 ∨ b=8 ∨ b=9 ∨ b=10 ∨ b=11 ∨ b=12 := by omega
    rcases e with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> apply sound <;> decide +kernel
#print axioms eight
end Check
end Occupancy
