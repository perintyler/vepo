import SmallRay
import ShortWord
namespace Exterior
namespace Packing
open Pivot
variable {α : Type} {xs : List α} {ys : List Nat} {ps : Counts.System α}
  {p : Counts.Rule α} {v : Vec} {n d i k : Nat}

def cons (a : Int) (x : Vec) : Vec
  | 0 => a
  | i+1 => x i

def columns (f : α → Int) : List α → Vec
  | [] => zero
  | x::xs => cons (f x) (columns f xs)

def coeff (xs : List α) (p : Counts.Rule α) := cons (-p.demand) (columns p.coeff xs)

def rows (xs : List α) (ps : Counts.System α) :=
  (List.range (xs.length+1)).map unit ++ ps.map (coeff xs)

def point (ys : List Nat) : Vec := cons 1 (columns (fun i : Nat => i) ys)

def read : Nat → Vec → List Nat
  | 0,_ => []
  | n+1,x => (x 0).toNat :: read n (tail x)

theorem covers : Covers (xs.length+1) (rows xs ps) :=
  fun i l => List.mem_append_left _ (List.mem_map.mpr ⟨i,List.mem_range.mpr l,rfl⟩)

theorem coordinates (f : α → Int) (l : i<xs.length) :
    ∃ x ∈ xs, columns f xs i=f x := by
  induction xs generalizing i with
  | nil => contradiction
  | cons x xs ih =>
    cases i with
    | zero => exact ⟨x,by simp,rfl⟩
    | succ i =>
      obtain ⟨t,m,e⟩ := ih (Nat.lt_of_succ_lt_succ l)
      exact ⟨t,List.mem_cons_of_mem _ m,e⟩

theorem intBound {a : Int} (h : a.natAbs ≤ k) : a*a ≤ (k:Int)*k := by
  have t := Nat.mul_le_mul h h
  rw [← Int.natAbs_mul] at t
  have e := square a
  rw [← Int.natCast_mul];omega

theorem bounded (l : 1 ≤ k) (g : Counts.Short.Fits xs k ps) :
    ∀ r ∈ rows xs ps, Bounded (xs.length+1) ((k:Int)*k) r := by
  intro r m i a
  apply intBound
  rcases List.mem_append.mp m with y|y
  · obtain ⟨j,_,rfl⟩ := List.mem_map.mp y
    unfold unit;split <;> omega
  obtain ⟨t,z,rfl⟩ := List.mem_map.mp y
  have f := g t z
  cases i with
  | zero => change (-(t.demand:Int)).natAbs ≤ k;have := f.1;omega
  | succ i =>
    obtain ⟨x,u,e⟩ := coordinates t.coeff (Nat.lt_of_succ_lt_succ a)
    change (columns t.coeff xs i).natAbs ≤ k
    rw [e];exact f.2 x u

theorem embed (f : α → Int) :
    dot xs.length (columns (fun i : Nat => i) ys) (columns f xs) = Counts.dot f xs ys := by
  induction xs generalizing ys with
  | nil => rfl
  | cons x xs ih =>
    cases ys with
    | nil => exact vanishes (fun _ _ => rfl) _
    | cons y ys =>
      rw [Counts.dot]
      change (y : Int)*f x + dot xs.length (columns _ ys) (columns f xs) = _
      rw [ih,Int.mul_comm]

theorem initial (t : Counts.Solves xs ys ps) : Feasible (xs.length+1) (rows xs ps) (point ys) := by
  intro r m
  rcases List.mem_append.mp m with y|y
  · obtain ⟨i,q,rfl⟩ := List.mem_map.mp y
    rw [eval _ (List.mem_range.mp q)]
    cases i with
    | zero => change (0:Int)≤1;omega
    | succ i =>
      change 0 ≤ columns (fun j : Nat => j) ys i
      clear t q y m
      induction ys generalizing i with
      | nil => exact Int.le_refl _
      | cons y ys ih =>
        cases i with
        | zero => exact Int.natCast_nonneg _
        | succ i => exact ih (i:=i)
  obtain ⟨p,z,rfl⟩ := List.mem_map.mp y
  have a := t p z
  unfold Counts.Holds at a
  change 0 ≤ 1*(-(p.demand : Int)) +
    dot xs.length (columns (fun i : Nat => i) ys) (columns p.coeff xs)
  rw [embed];omega

#print axioms initial

end Packing
end Exterior
