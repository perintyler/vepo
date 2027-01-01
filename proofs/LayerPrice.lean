import LayerSpace
namespace EndTrim
namespace Layers
open scoped Classical
variable {X I : Type} {xs : List X} {A : X → Prop} {F : I → X → Prop}
variable {i : I} {is js : List I} {n d k q g : Nat} {ms : Word}

variable {W M B N m a b lo hi : Int}

variable {U V0 Y Z H J C : Int}

variable {D K P h j e : Nat} {edges : List I → Nat}

theorem missing (h : e<pairs n) :
    power (exponent P D K n e)≤power (scale P D K n-K) := by
  apply grow
  have := Nat.mul_le_mul_left K h
  rw [Nat.mul_succ] at this
  unfold scale exponent
  omega

theorem future (s : Space P D K n) (m : e≤pairs (n+1)) :
    power (exponent P D K (n+1) e)≤power (scale P D K n-K) := by
  apply grow
  have z := Nat.mul_le_mul_left K m
  rw [pairs,Nat.mul_add] at z
  have y := s.later
  have t := s.enough
  rw [show n+3=n+2+1 by omega,Nat.mul_succ] at y
  rw [show n+3=n+2+1 by omega,Nat.succ_mul] at t
  unfold scale exponent
  rw [show n+1+2=n+2+1 by omega,Nat.succ_mul]
  omega

def Spectrum (xs : List X) (A : X → Prop) (F : I → X → Prop) (is : List I)
    (edges : List I → Nat) (P D K n : Nat) :=
  ∀ j, j≤n+1 → ∀ js∈picks j is, edges js≤pairs j ∧
    weight xs A F js=power (exponent P D K j (edges js))

def complete (edges : List I → Nat) (js : List I) := edges js=pairs js.length

noncomputable def answer (is : List I) (edges : List I → Nat) (n : Nat) :=
  hits (picks n is) (complete edges)

theorem price (s : Space P D K n) (y : Spectrum xs A F is edges P D K n)
    (small : H+J+C<power (scale P D K n))
    (noise : 0≤avoid xs A F is-U ∧ avoid xs A F is-U≤C)
    (h : (picks n is).length*power (scale P D K n-K) ≤ H)
    (z : (picks (n+1) is).length*power (scale P D K n-K) ≤ J)
    (room : (picks n is).length<power K) :
    select n (power (scale P D K n)) (power K) J C U=answer is edges n := by
  apply layerRule _ _ _ _ _ noise h z small (Int.natCast_nonneg _) room
  · intro j m js a
    rw [(y j (by omega) js a).2]
    exact past s m
  · intro js a b
    rw [complete,lengthPick a] at b
    rw [(y n (by omega) js a).2,b]
    rfl
  · intro js a b
    rw [complete,lengthPick a] at b
    obtain ⟨u,v⟩ := y n (by omega) js a
    rw [v]
    exact missing (by omega)
  intro js a
  obtain ⟨u,v⟩ := y (n+1) (by omega) js a
  rw [v]
  exact future s u

#print axioms price
end Layers
end EndTrim
