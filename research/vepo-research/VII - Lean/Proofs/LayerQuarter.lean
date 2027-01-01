import LayerBits
namespace EndTrim
namespace Layers
open scoped Classical
variable {X I : Type} {xs : List X} {A : X → Prop} {F : I → X → Prop}
variable {i : I} {is js : List I} {n d k q g : Nat} {ms : Word}

variable {W M B N m a b lo hi : Int}

variable {U V0 Y Z H J C : Int}

variable {D K P h j e : Nat} {edges : List I → Nat}

theorem large (s : Space P D K n) : K≤scale P D K n := by
  have h := s.enough
  have y := s.earlier
  rw [show n+3=n+2+1 by omega,Nat.succ_mul] at h
  rw [Nat.mul_succ] at y
  unfold scale exponent
  omega

def quarter (P D K n : Nat) := power (scale P D K n-2)

theorem bill (s : Space P D K n) (k : digits q*(n+1)+2≤K) (h : j≤n+1) :
    (picks j (shifts q)).length*power (scale P D K n-K) ≤ quarter P D K n := by
  have e : ((picks j (shifts q)).length : Int)≤power (digits q*(n+1)) :=
    Int.ofNat_le.mpr (block q n h)
  apply Int.le_trans (Int.mul_le_mul_of_nonneg_right e (show 0≤power (scale P D K n-K) from Int.natCast_nonneg _))
  rw [←addPow,quarter]
  have := large s
  exact grow (by omega)

theorem headroom (s : Space P D K n) (k : 2≤K) :
    quarter P D K n+quarter P D K n+quarter P D K n<power (scale P D K n) := by
  have := large s
  have y : power (scale P D K n)=quarter P D K n*4 := by
    have z := addPow (scale P D K n-2) 2
    rw [Nat.sub_add_cancel (by omega)] at z
    exact z
  have u : 0<quarter P D K n := Int.ofNat_lt.mpr (Nat.pow_pos (by decide))
  omega

theorem correction (p : g≤P) (h : (n+3)*D+digits (2*q)+2≤g+K*pairs n) :
    (↑(2^D*((2*q+1)*2^(P-g)) : Nat) : Int)≤quarter P D K n := by
  have z := Nat.mul_le_mul_left (2^D) (Nat.mul_le_mul_right (2^(P-g)) (byBits (2*q)))
  rw [←Nat.pow_add,←Nat.pow_add] at z
  apply Int.le_trans (Int.ofNat_le.mpr z)
  apply grow
  rw [show n+3=n+2+1 by omega,Nat.succ_mul] at h
  unfold scale exponent
  omega

#print axioms correction
end Layers
end EndTrim
