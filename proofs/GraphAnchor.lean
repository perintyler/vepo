import GraphRuler
namespace EndTrim
namespace Layers
namespace Graph
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

def span (m g : Nat) := L m*(g+1)
def anchor (m g i : Nat) := 4*span m g+ruler m i*(g+1)
def stop (m g : Nat) := 10*span m g
def other (m g i : Nat) := stop m g-anchor m g i

theorem positive (m g : Nat) : g+1≤span m g := by
  have h : 0<L m := Nat.mul_pos (by decide) (Nat.pow_pos (Nat.succ_pos _))
  simpa [span] using Nat.mul_le_mul_right (g+1) h

theorem band (h : i<m) :
    4*span m g≤anchor m g i ∧ 4*anchor m g i<17*span m g := by
  have u := Nat.mul_lt_mul_of_pos_right (rulerBound h) (show 0<g+1 by omega)
  unfold anchor span L
  rw [Nat.mul_assoc 4]
  omega

theorem gap (h : i<j) : anchor m g i+(g+1)≤anchor m g j := by
  have y := Nat.mul_le_mul_right (g+1) (strict (m:=m) h)
  rw [Nat.succ_mul] at y
  unfold anchor;omega

theorem anchorInj (e : anchor m g i=anchor m g j) : i=j := by
  rcases Nat.lt_trichotomy i j with h|h|h
  · have := gap (m:=m) (g:=g) h;omega
  · exact h
  have := gap (m:=m) (g:=g) h;omega

theorem identify (a : i<j) (b : j<m) (c : k<l) (d : l<m)
    (e : anchor m g j-anchor m g i=anchor m g l-anchor m g k) : i=k ∧ j=l := by
  unfold anchor at e
  rw [Nat.add_sub_add_left,Nat.add_sub_add_left,← Nat.sub_mul,← Nat.sub_mul] at e
  exact sidon a b c d (Nat.eq_of_mul_eq_mul_right (Nat.succ_pos g) e)

#print axioms identify
end Graph
end Layers
end EndTrim
