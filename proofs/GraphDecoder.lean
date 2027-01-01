import GraphDouble
namespace EndTrim
namespace Layers
namespace Graph
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

def order (m : Nat) := m+4
def guard (m : Nat) := spacing (order m)
def radius (m : Nat) := stop m (guard m)

theorem equalDistance (m : Nat) : radius m=distance (order m) (L m) := by
  simp only [radius,stop,span,distance,guard,Nat.mul_assoc]

theorem limit (m : Nat) : L m ≤ 4*(order m)^3 :=
  Nat.mul_le_mul_left 4 (Nat.pow_le_pow_left (by unfold order;omega) 3)

def readCliques (ms : Word) (m n N : Nat) : Int :=
  solve ms (order m) (L m) n N / 2

structure Layout (ms : Word) (m n : Nat) (G : Nat → Nat → Prop) : Prop where
  count : markers ms=holes (order m)
  safe : Guards ms (radius m) (guard m)
  model : Model ms (radius m) (copies (order m)) n (score m (guard m) G)

theorem graph {ms : Word} (t : 0<n) (u : n≤m) (a : Layout ms m n G) :
    readCliques ms m n (texts (single ms (order m) (L m)) (2*radius m)).length=
      cliques m n G := by
  have b := a.safe
  have z := a.model
  rw [equalDistance] at b z
  have h := direct (show n+4≤order m by unfold order;omega)
    (limit m) (show 0<L m from Nat.mul_pos (by decide) (Nat.pow_pos (Nat.succ_pos _))) a.count b z
  rw [← equalDistance] at h
  rw [readCliques,h]
  change answer (shifts (stop m (guard m))) _ _ / 2=_
  rw [double t,Int.mul_ediv_cancel_left _ (by decide)]

#print axioms graph
end Graph
end Layers
end EndTrim
