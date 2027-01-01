import LayerBias
namespace EndTrim
namespace Layers
open scoped Classical
variable {X I : Type} {xs : List X} {A : X → Prop} {F : I → X → Prop}
variable {i : I} {is js : List I} {n d k q g : Nat} {ms : Word}

variable {W M B N m a b lo hi : Int}

variable {U V0 Y Z H J C : Int}

def bias (n : Nat) (J C : Int) := J+if sign n 1=1 then C else 0

theorem signedRange (x : 0≤V0-U) (y : V0-U≤C) :
    0≤sign n U-sign n V0+(bias n J C-J) ∧
      sign n U-sign n V0+(bias n J C-J)≤C := by
  unfold bias
  rcases signCases n with h|h
  · rw [h]
    simp;omega
  rw [h]
  change 0≤ -U - -V0+(J+(if (-1:Int)=1 then C else 0)-J) ∧
    -U - -V0+(J+(if (-1:Int)=1 then C else 0)-J)≤C
  simp;omega

def select (n : Nat) (W M J C U : Int) := read W M (bias n J C) (sign n U)

theorem scalar (small : H+J+C<W) (hu : 0≤m) (hv : m<M)
    (low : W*M ∣ Y-Z)
    (head : 0≤Z-m*W ∧ Z-m*W≤H)
    (next : 0≤Y-sign n V0 ∧ Y-sign n V0≤J)
    (noise : 0≤V0-U ∧ V0-U≤C) : select n W M J C U=m := by
  obtain ⟨c,h⟩ := low
  have r := signedRange (n:=n) (J:=J) noise.1 noise.2
  have e : (m+c*M)*W=m*W+(Y-Z) := by rw [h];grind
  have t : rounded W (bias n J C) (sign n U)=m+c*M := by
    rw [rounded,Int.ediv_eq_iff_of_pos (by omega),e]
    omega
  rw [select,read,t,Int.add_mul_emod_self_right,Int.emod_eq_of_lt hu hv]

#print axioms scalar
end Layers
end EndTrim
