import LayerOne
namespace EndTrim
namespace Layers
open scoped Classical
variable {X I : Type} {xs : List X} {A : X → Prop} {F : I → X → Prop}
variable {i : I} {is js : List I} {n d k q g : Nat} {ms : Word}

variable {W M B N m a b lo hi : Int}

variable {U V0 Y Z H J C : Int}

variable {D K P h j e : Nat} {edges : List I → Nat}

variable {t L : Nat}

def copies (t : Nat) := 16*t^2
def holes (t : Nat) := copies t * t^2
def spacing (t : Nat) := 4*t*holes t
def distance (t L : Nat) := 10*L*(spacing t+1)

theorem spacingLaw (t : Nat) : spacing t=64*t^5 := by
  unfold spacing holes copies
  grind

theorem distBound (m : 4≤t) (h : L≤4*t^3) :
    2*distance t L+1 < 2^14*t^8 := by
  have a : 0<t^5 := Nat.pow_pos (by omega)
  have b : 0<t^8 := Nat.pow_pos (by omega)
  have e : spacing t+1≤128*t^5 := by rw [spacingLaw];omega
  have z := Nat.mul_le_mul (Nat.mul_le_mul_left 10 h) e
  unfold distance
  rw [show 10*(4*t^3)*(128*t^5)=5120*t^8 by grind] at z
  omega

theorem distBits (m : 4≤t) (h : L≤4*t^3) (y : q≤2*distance t L) :
    digits q≤14+8*t := by
  by_cases z : q=0
  · subst q; unfold digits; simp;omega
  apply (Nat.log2_lt z).mpr
  apply Nat.lt_trans (Nat.lt_succ_of_le y)
  apply Nat.lt_of_lt_of_le (distBound m h)
  rw [Nat.pow_add,Nat.mul_comm 8 t,Nat.pow_mul]
  exact Nat.mul_le_mul_left _ (Nat.pow_le_pow_left (Nat.le_of_lt Nat.lt_two_pow_self) _)

#print axioms distBits
end Layers
end EndTrim
