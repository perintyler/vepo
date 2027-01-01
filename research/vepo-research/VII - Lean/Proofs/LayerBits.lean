import LayerPrice
namespace EndTrim
namespace Layers
open scoped Classical
variable {X I : Type} {xs : List X} {A : X → Prop} {F : I → X → Prop}
variable {i : I} {is js : List I} {n d k q g : Nat} {ms : Word}

variable {W M B N m a b lo hi : Int}

variable {U V0 Y Z H J C : Int}

variable {D K P h j e : Nat} {edges : List I → Nat}

theorem lengthBound (is : List I) (n : Nat) : (picks n is).length≤is.length^n := by
  induction is generalizing n with
  | nil => cases n <;> simp [picks]
  | cons i is ih =>
    cases n with
    | zero => simp [picks]
    | succ n =>
      rw [picks,List.length_append,List.length_map,List.length_cons,Nat.pow_succ]
      have e := Nat.add_le_add (ih (n+1)) (ih n)
      rw [Nat.pow_succ,←Nat.mul_succ] at e
      exact Nat.le_trans e (Nat.mul_le_mul_right _ (Nat.pow_le_pow_left (Nat.le_succ _) _))

def digits (q : Nat) := q.log2+1

theorem byBits (q : Nat) : q+1≤2^(digits q) := by
  by_cases z : q=0
  · subst q;decide
  exact (Nat.log2_lt z).mp (Nat.lt_succ_self _)

theorem block (q n : Nat) (h : j≤n+1) :
    (picks j (shifts q)).length ≤ 2^(digits q*(n+1)) := by
  rw [Nat.pow_mul]
  have m : (shifts q).length≤2^(digits q) := by
    simp only [shifts,List.length_map,List.length_range]
    have := byBits q
    omega
  exact Nat.le_trans (lengthBound ..) (Nat.le_trans (Nat.pow_le_pow_left m _)
    (Nat.pow_le_pow_right (Nat.pow_pos (by decide)) h))

theorem roomLeft (k : digits q*(n+1)+2≤K) : (picks n (shifts q)).length < power K := by
  apply Int.ofNat_lt.mpr
  have u := block q n (Nat.le_succ _)
  have y := Nat.pow_le_pow_right (by decide : 0<2) k
  have z : 0<(2:Nat)^(digits q*(n+1)) := Nat.pow_pos (by decide)
  rw [Nat.pow_add] at y
  omega

#print axioms roomLeft
end Layers
end EndTrim
