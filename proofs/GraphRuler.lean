import GraphTwice
namespace EndTrim
namespace Layers
namespace Graph
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

def ruler (m i : Nat) := i+(m+1)*i^2
def L (m : Nat) := 4*(m+1)^3

theorem strict (h : i<j) : ruler m i<ruler m j := by
  have := Nat.mul_le_mul_left (m+1) (Nat.pow_le_pow_left (Nat.le_of_lt h) 2)
  unfold ruler;omega

theorem rulerBound (h : i<m) : ruler m i<(m+1)^3 := by
  have y := Nat.mul_le_mul_left (m+1) (Nat.pow_le_pow_left (Nat.le_of_lt h) 2)
  have a : (m+1)^3=(m+1)*m^2+(2*m^2+3*m+1) := by grind
  unfold ruler
  omega

theorem rulerGap (h : i<j) :
    ruler m j-ruler m i=(j-i)+(m+1)*((j-i)*(j+i)) := by
  obtain ⟨r,e⟩ := Nat.exists_eq_add_of_le (Nat.le_of_lt h)
  subst j
  rw [Nat.add_sub_cancel_left]
  apply Nat.sub_eq_of_eq_add
  unfold ruler
  grind

theorem sidon (a : i<j) (b : j<m) (c : k<l) (d : l<m)
    (e : ruler m j-ruler m i=ruler m l-ruler m k) : i=k ∧ j=l := by
  rw [rulerGap a,rulerGap c] at e
  have h := congrArg (· % (m+1)) e
  simp only [Nat.add_mul_mod_self_left,Nat.mod_eq_of_lt (show j-i<m+1 by omega),
    Nat.mod_eq_of_lt (show l-k<m+1 by omega)] at h
  rw [←h] at e
  have y := Nat.eq_of_mul_eq_mul_left (Nat.succ_pos m) (Nat.add_left_cancel e)
  have z := Nat.eq_of_mul_eq_mul_left (show 0<j-i by omega) y
  omega

theorem squares : 5^2-1^2=(7:Nat)^2-5^2 := by decide

#print axioms sidon
end Graph
end Layers
end EndTrim
