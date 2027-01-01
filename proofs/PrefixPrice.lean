import PairShift
namespace Envelope
namespace Prefix
open Copies MaxKey
variable {I : Nat → Prop} {H : Row} {u v : Word} {x y c B n k : Nat}

def suffix (B n k : Nat) := List.replicate n B ++ List.replicate k (B+1)

theorem joined {P : Row} (a : Common P u x) (h : P B x 1) {j} (g : P (B+1) x j) :
    Common P (u++suffix B n k) x := by
  apply join.mpr
  refine ⟨a,join.mpr ⟨?_,?_⟩⟩
  · intro i m
    obtain ⟨_,rfl⟩ := List.mem_replicate.mp m
    exact ⟨_,h⟩
  intro i m
  obtain ⟨_,rfl⟩ := List.mem_replicate.mp m
  exact ⟨_,g⟩

theorem price (h : Bound I H B) (r : UnitRows I H) (i : I x) (j : I y)
    (e : x ≠ y) (o : Over I u) (a : Common H u x) (b : Common H u y)
    (p : 2 ≤ u.length) (z : cost H u x + 2*k < n) :
    Picks (Path (pair B x y) H) (u++suffix B n k) x ↔
    Before (cost H u x+k) x (cost H u y) y := by
  let P := Path (pair B x y) H
  have s := separate h x y
  obtain ⟨⟨px,dx⟩,⟨py,dy⟩,⟨qx,ex⟩,⟨qy,ey⟩⟩ := direct h r i j e
  have A : Common P (u++suffix B n k) x := joined ((oldCommon s o).mpr a) px qx
  have C : Common P (u++suffix B n k) y := joined ((oldCommon s o).mpr b) py qy
  have sum (c : Nat) : cost P (u++suffix B n k) c =
      cost H u c + (n*dist P B c+k*dist P (B+1) c) := by
    rw [added,oldCost s o,suffix,added,many,many]
  have X := sum x
  have Y := sum y
  rw [dx,ex,Nat.mul_one] at X
  rw [dy,ey,Nat.mul_one,Nat.mul_one] at Y
  rw [pick (by simp;omega)]
  constructor
  · rintro ⟨_,t⟩
    have z := t _ C
    rw [X,Y] at z
    unfold Before at *
    omega
  intro cmp
  refine ⟨A,fun c t => ?_⟩
  by_cases ca : c=x
  · subst c
    exact .inr ⟨rfl,Nat.le_refl _⟩
  by_cases cb : c=y
  · subst c
    rw [X,Y]
    unfold Before at *
    omega
  obtain ⟨m,g⟩ := join.mp t
  obtain ⟨v,hv⟩ := List.exists_mem_of_ne_nil u (by intro eq;subst u;simp at p)
  obtain ⟨_,l⟩ := (oldCommon s o).mp m v hv
  have pn : n ≠ 0 := by omega
  have uB := (join.mp g).1 B (by simp [pn])
  have hi := Nat.mul_le_mul_left n (outsidePair h r i j (h.row _ _ _ l).2 ca cb uB)
  change n*2 ≤ n*dist P B c at hi
  rw [X,sum c]
  exact .inl (by omega)

theorem boundary (h : Bound I H B) (r : UnitRows I H) (i : I x) (j : I y)
    (e : x ≠ y) (o : Over I u) (p : Picks H u x) (b : Common H u y)
    (z : cost H u x + 2*k < n) :
    Picks (Path (pair B x y) H) (u++suffix B n k) x ↔ k < need H u x y := by
  rw [price h r i j e o ((pick p.1).mp p).1 b p.1 z]
  unfold Before need
  split <;> omega

#print axioms boundary
end Prefix
end Envelope
