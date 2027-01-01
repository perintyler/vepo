import LayerDistance
namespace EndTrim
namespace Layers
open scoped Classical
variable {X I : Type} {xs : List X} {A : X → Prop} {F : I → X → Prop}
variable {i : I} {is js : List I} {n d k q g : Nat} {ms : Word}

variable {W M B N m a b lo hi : Int}

variable {U V0 Y Z H J C : Int}

variable {D K P h j e : Nat} {edges : List I → Nat}

variable {t L : Nat}

theorem square (m : n+4≤t) : pairs n+1≤t^2 ∧ n+3≤t^2 := by
  have z := Nat.mul_le_mul (show n+2≤t by omega) (show n+1≤t by omega)
  have h := pairsLaw n
  have := Nat.mul_le_mul_right t (show 4≤t by omega)
  rw [Nat.pow_two]
  omega

theorem explicitSpace (m : n+4≤t) (w : spacing t≤P) :
    Space P (holes t) (copies t) n := by
  have y := square m
  exact ⟨Nat.le_trans (Nat.mul_le_mul_right (holes t) (show n+3≤4*t by omega)) w,
    Nat.mul_le_mul_left _ y.1,Nat.mul_le_mul_left _ y.2⟩

theorem explicitBits (m : n+4≤t) (h : L≤4*t^3) :
    digits (distance t L)*(n+1)+2≤copies t := by
  have a := distBits (by omega) h (show distance t L≤2*distance t L by omega)
  have b := Nat.mul_le_mul (show digits (distance t L)≤12*t by omega) (show n+1≤t by omega)
  have z : 0<t*t := Nat.mul_pos (by omega) (by omega)
  rw [Nat.mul_assoc] at b
  unfold copies
  rw [Nat.pow_two]
  omega

theorem explicitPhase (m : n+4≤t) (h : L≤4*t^3) :
    (n+3)*holes t+digits (2*distance t L)+2≤spacing t+copies t*pairs n := by
  have a := distBits (by omega) h (Nat.le_refl _)
  have b := Nat.mul_le_mul_right (holes t) m
  rw [show n+4=n+3+1 by omega,Nat.succ_mul] at b
  have y : 16*t≤holes t := by
    have z := Nat.mul_le_mul_left t (show 1≤t by omega)
    have u : t≤t^2 := by rw [Nat.pow_two];omega
    exact Nat.le_trans (Nat.mul_le_mul_left _ u)
      (by simpa [holes,copies] using Nat.mul_le_mul_left (16*t^2) (show 1≤t^2 by omega))
  unfold spacing
  rw [Nat.mul_assoc]
  omega

#print axioms explicitPhase
end Layers
end EndTrim
