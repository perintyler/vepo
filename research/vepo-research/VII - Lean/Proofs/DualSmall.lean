import DualPositive
namespace Counts
namespace Dual
variable {α : Type} {x : α} {xs : List α} {ps : System α} {p q : Rule α} {ys zs : List Nat}
open Exterior.Packing
variable {k y : Nat}

def lines (xs : List α) (ps : System α) :=
  (List.range ps.length).map Exterior.unit ++ xs.map (fun x => columns (column x) ps)

theorem fits (a : Magnitude xs ps k) (l : 1≤k) :
    ∀ r ∈ lines xs ps, Exterior.Bounded ps.length ((k:Int)*k) r := by
  intro r m i t
  apply intBound
  rcases List.mem_append.mp m with h|h
  · obtain ⟨j,_,rfl⟩ := List.mem_map.mp h
    unfold Exterior.unit;split <;> omega
  obtain ⟨x,e,rfl⟩ := List.mem_map.mp h
  obtain ⟨q,b,f⟩ := coordinates (column x) t
  rw [f,column,Int.natAbs_neg]
  exact a q b x e

theorem starts (e : ∀ x ∈ xs, 0 ≤ dot (column x) ps ys) :
    Exterior.Pivot.Feasible ps.length (lines xs ps) (columns (fun i : Nat => i) ys) := by
  intro r m
  rcases List.mem_append.mp m with h|h
  · obtain ⟨j,t,rfl⟩ := List.mem_map.mp h
    rw [Exterior.eval _ (List.mem_range.mp t)]
    clear e t h m
    induction ys generalizing j with
    | nil => exact Int.le_refl _
    | cons y ys ih =>
      cases j with
      | zero => exact Int.natCast_nonneg _
      | succ i => exact ih (j:=i)
  obtain ⟨x,t,rfl⟩ := List.mem_map.mp h
  rw [embed]
  exact e x t

theorem compress (a : Magnitude xs (p::ps) k) (l : 1≤k) (r : 0<p.demand)
    (b : 0<y) (h : ∀ x ∈ xs, 0 ≤ dot (column x) (p::ps) (y::ys)) :
    ∃ ws, Solves (p::ps) ws (dual xs) ∧ ws.length=ps.length+1 ∧
      ∀ z ∈ ws, z ≤ (sqCap ps.length k).sqrt := by
  have f : Exterior.Pivot.Covers (ps.length+1) (lines xs (p::ps)) :=
    fun i g => List.mem_append_left _ (List.mem_map.mpr ⟨i,List.mem_range.mpr g,rfl⟩)
  obtain ⟨u,P,F,V⟩ := Exterior.Pivot.smallRay f (starts h) (by change 0 < (y:Int);omega)
    (Exterior.square _) (fits a l)
  have t (i) (g : i<ps.length+1) : 0 ≤ u i ∧ u i*u i ≤ (sqCap ps.length k:Int) := by
    simpa only [sqCap,Int.natCast_mul,Int.natCast_pow] using V i g
  obtain ⟨e,_,w⟩ := readBound t
  refine ⟨_,shape.mpr ⟨?_,fun x m => ?_⟩,e,w⟩
  · rw [Exterior.Packing.read,dot]
    have z := Int.mul_pos (show 0 < rhs p by unfold rhs;omega) P
    rw [Int.toNat_of_nonneg (by omega)]
    have := nonnegative (ps:=ps) (ys:=Exterior.Packing.read ps.length (Exterior.tail u))
    omega
  rw [show ps.length+1=(p::ps).length from rfl,recover (xs:=p::ps) _ (fun i g => (t i g).1)]
  exact F _ (List.mem_append_right _ (List.mem_map.mpr ⟨x,m,rfl⟩))

#print axioms compress
end Dual
end Counts
