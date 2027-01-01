import LayerRule
namespace EndTrim
namespace Layers
open scoped Classical
variable {X I : Type} {xs : List X} {A : X → Prop} {F : I → X → Prop}
variable {i : I} {is js : List I} {n d k q g : Nat} {ms : Word}

variable {W M B N m a b lo hi : Int}

variable {U V0 Y Z H J C : Int}

variable {D K P h j e : Nat} {edges : List I → Nat}

def pairs : Nat → Nat
  | 0 => 1
  | n+1 => pairs n+(n+2)

theorem pairsLaw (n : Nat) : 2*pairs n=(n+2)*(n+1) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [pairs,Nat.mul_add,ih]
    grind

def exponent (P D K n e : Nat) := P-(n+2)*D+K*e
def scale (P D K n : Nat) := exponent P D K n (pairs n)

def power (n : Nat) : Int := ↑(2^n : Nat)

theorem divides (h : j≤e) : power j ∣ power e := by
  rw [power,power,Int.ofNat_dvd]
  exact ⟨2^(e-j),by rw [←Nat.pow_add,show j+(e-j)=e by omega]⟩

theorem grow (h : j≤e) : power j≤power e :=
  Int.ofNat_le.mpr (Nat.pow_le_pow_right (by decide) h)

theorem addPow (a b : Nat) : power (a+b)=power a*power b := by
  simp [power,Nat.pow_add]

structure Space (P D K n : Nat) : Prop where
  enough : (n+3)*D≤P
  earlier : K*(pairs n+1)≤D
  later : K*(n+3)≤D

theorem past (s : Space P D K n) (m : j<n) :
    power (scale P D K n)*power K ∣ power (exponent P D K j e) := by
  rw [←addPow]
  apply divides
  have z := Nat.mul_le_mul_right D (show j+2+1≤n+2 by omega)
  rw [Nat.succ_mul] at z
  have b := s.enough
  rw [show n+3=n+2+1 by omega,Nat.succ_mul] at b
  have t := s.earlier
  rw [Nat.mul_succ] at t
  unfold scale exponent
  omega

#print axioms past
end Layers
end EndTrim
