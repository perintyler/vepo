import RetryPrice
import DirectTag
namespace Envelope
namespace FixedLoss
open PairOracle
variable {Q R α : Type} {k e m a b i j n : Nat} {F : Nat → α}

inductive Seen (f : Q → R) : List Q → List (Option R) → Nat → Prop
  | nil {e : Nat} : Seen f [] [] e
  | ok {q : Q} {qs : List Q} {w : List (Option R)} {e : Nat} {r : R} : r=f q → Seen f qs w e → Seen f (q::qs) (some r::w) e
  | lost {q : Q} {qs : List Q} {w : List (Option R)} {e : Nat} : Seen f qs w e → Seen f (q::qs) (none::w) (e+1)

open Classical in
noncomputable def gap (f g : Q → R) : List Q → Nat
  | [] => 0
  | q::qs => gap f g qs + if f q=g q then 0 else 1

variable {f g : Q → R} {qs : List Q} {w : List (Option R)}

theorem close (u : Seen f qs w e) (v : Seen g qs w e) : gap f g qs ≤ e := by
  induction u with
  | nil => exact Nat.zero_le _
  | @ok q qs w e r eq h ih =>
    cases v with
    | ok p t =>
      have := ih t
      rw [gap]
      grind
  | lost h ih =>
    cases v with
    | lost t =>
      have := ih t
      rw [gap]
      split <;> omega

theorem hide (d : gap f g qs ≤ e) : ∃ w, Seen f qs w e ∧ Seen g qs w e := by
  induction qs generalizing e with
  | nil => exact ⟨[],.nil,.nil⟩
  | cons q qs ih =>
    rw [gap] at d
    split at d
    · rename_i h
      obtain ⟨w,r,t⟩ := ih (e:=e) (by omega)
      exact ⟨_,.ok rfl r,.ok h t⟩
    cases e with
    | zero => omega
    | succ e =>
      obtain ⟨w,r,t⟩ := ih (e:=e) (by omega)
      exact ⟨_,.lost r,.lost t⟩

theorem size (f g : Q → R) (qs : List Q) : gap f g qs ≤ qs.length := by
  induction qs with
  | nil => exact Nat.le_refl _
  | cons q qs ih => rw [gap,List.length_cons];split <;> omega

#print axioms close
#print axioms hide
end FixedLoss
end Envelope
