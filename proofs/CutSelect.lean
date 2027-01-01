import CutMatch
namespace CutModel
namespace Selector

def wall (k : Nat) := k+2*2^k
def lift (k j : Nat) (z : Bits) : Bits := fun n =>
  if n<k then j.testBit n else
  if n<wall k then z n else
  if n=a k j then z (u k j) && z (v k j) else
  if n=b k j then false else decide ((n-wall k)%2=1)

variable {k i j : Nat} {z : Bits}

theorem visible (h : i<2^k) (z : Bits) (j : Nat) :
    lift k j z (u k i)=z (u k i) ∧ lift k j z (v k i)=z (v k i) := by
  unfold lift u v wall
  (repeat' split) <;> first | exact ⟨rfl,rfl⟩ | omega

theorem chosen (k j : Nat) (z : Bits) : Match k j (lift k j z) :=
  fun i h => by simp [lift,h]

theorem on (p : j<2^k) (g : Good (z (u k j)) (z (v k j))) :
    price (block k j) (lift k j z)= -1 := by
  obtain ⟨x,y⟩ := visible p z j
  have r : lift k j z (a k j)=(z (u k j) && z (v k j)) := by
    unfold lift a wall
    (repeat' split) <;> first | rfl | omega | (simp <;> omega)
  have s : lift k j z (b k j)=false := by
    unfold lift a b wall
    (repeat' split) <;> first | rfl | omega | (simp <;> omega)
  rw [blockLaw,x,y,r,s,(eqWord ..).mpr (chosen k j z)]
  cases h : z (u k j) <;> cases e : z (v k j) <;> first | rfl | exact False.elim (g ⟨h,e⟩)

theorem off (h : i≠j) (k : Nat) (z : Bits) :
    price (block k i) (lift k j z)=0 := by
  have r : lift k j z (a k i)=false := by
    unfold lift a b wall
    (repeat' split) <;> first | rfl | omega | (simp <;> omega)
  have s : lift k j z (b k i)=true := by
    unfold lift a b wall
    (repeat' split) <;> first | rfl | omega | (simp <;> omega)
  rw [blockLaw,r,s]
  simp [charge,bit]
  omega

#print axioms on
#print axioms off
end Selector
end CutModel
