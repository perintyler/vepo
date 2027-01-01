import CountColumns
namespace Exterior
namespace Packing
open Pivot
variable {α : Type} {xs : List α} {ys : List Nat} {ps : Counts.System α}
  {p : Counts.Rule α} {v : Vec} {n d i k : Nat}

def sqCap (d k : Nat) := (d * (k*k))^d
def cap (d k : Nat) := d * (sqCap d k).sqrt

theorem root (h : i*i ≤ n) : i ≤ n.sqrt := by
  apply Nat.le_of_not_gt
  intro g
  have := Nat.mul_le_mul g g
  have := Nat.lt_succ_sqrt n
  omega

theorem recover (f : α → Int) (h : ∀ i, i<xs.length → 0 ≤ v i) :
    Counts.dot f xs (read xs.length v) = dot xs.length v (columns f xs) := by
  induction xs generalizing v with
  | nil => rfl
  | cons x xs ih =>
    have a := h 0 (by simp)
    have g : ∀ i, i<xs.length → 0 ≤ tail v i :=
      fun i l => h (i+1) (Nat.succ_lt_succ l)
    rw [List.length_cons,read,Counts.dot,ih g,Int.toNat_of_nonneg a,Int.mul_comm (f x)]
    rfl

theorem readBound (h : ∀ i, i<n → 0 ≤ v i ∧ v i*v i ≤ (k : Int)) :
    (read n v).length=n ∧ (read n v).sum ≤ n*k.sqrt ∧
    ∀ a ∈ read n v, a ≤ k.sqrt := by
  induction n generalizing v with
  | zero => simp [read]
  | succ n ih =>
    obtain ⟨l,b,t⟩ := ih (v:=tail v) (fun i a => h (i+1) (by omega))
    obtain ⟨g,y⟩ := h 0 (by omega)
    have a : (v 0).toNat ≤ k.sqrt := by
      apply root
      have r : (((v 0).toNat * (v 0).toNat : Nat) : Int) ≤ k := by
        rw [Int.natCast_mul,Int.toNat_of_nonneg g];exact y
      omega
    rw [read,List.length_cons,l,List.sum_cons,Nat.succ_mul]
    refine ⟨rfl,by omega,fun c m => ?_⟩
    rcases List.mem_cons.mp m with rfl|m
    · exact a
    exact t c m

theorem solve (a : Counts.Solves xs ys ps) (b : Counts.Short.Fits xs k ps) (l : 1 ≤ k) :
    ∃ zs, Counts.Solves xs zs ps ∧ zs.length=xs.length ∧ zs.sum ≤ cap xs.length k ∧
    ∀ c ∈ zs, c ≤ (sqCap xs.length k).sqrt := by
  obtain ⟨u,g,F,V⟩ := smallRay covers (initial a) (by change (0:Int)<1;omega)
    (square _) (bounded l b)
  have t (i) (h : i<xs.length) : 0 ≤ tail u i ∧ tail u i*tail u i ≤ (sqCap xs.length k : Int) := by
    simpa only [tail,sqCap,Int.natCast_pow,Int.natCast_mul] using V (i+1) (Nat.succ_lt_succ h)
  refine ⟨_,?_,readBound t⟩
  intro p r
  have e := F _ (List.mem_append_right _ (List.mem_map.mpr ⟨p,r,rfl⟩))
  change 0 ≤ u 0*(-(p.demand:Int)) + dot xs.length (tail u) (columns p.coeff xs) at e
  have y := Int.mul_le_mul_of_nonneg_right (show 1 ≤ u 0 by omega)
    (Int.natCast_nonneg p.demand)
  rw [Int.one_mul] at y
  rw [Int.mul_neg] at e
  rw [Counts.Holds,recover _ (fun i m => (t i m).1)]
  omega

theorem formula {cs : Counts.Formula α} (a : Counts.Models xs ys cs)
    (b : Counts.Short.Cap xs k cs) (l : 1 ≤ k) :
    ∃ zs, Counts.Models xs zs cs ∧ zs.length=xs.length ∧ zs.sum ≤ cap xs.length k := by
  obtain ⟨us,t,g⟩ := Counts.iffPlan.mp a
  obtain ⟨zs,v,e,h,_⟩ := solve g (Counts.Short.fitsPlan b t) l
  exact ⟨zs,Counts.iffPlan.mpr ⟨us,t,v⟩,e,h⟩

theorem mono (h : n≤d) (l : 1 ≤ k) : cap n k ≤ cap d k := by
  by_cases e : d=0
  · have := Nat.eq_zero_of_le_zero (e ▸ h)
    subst d;subst n;exact Nat.le_refl _
  apply Nat.mul_le_mul h
  apply root
  exact Nat.le_trans (Nat.sqrt_le _) (Nat.le_trans
    (Nat.pow_le_pow_left (Nat.mul_le_mul_right _ h) n)
    (Nat.pow_le_pow_right (Nat.mul_pos (by omega) (Nat.mul_pos l l)) h))

#print axioms solve
#print axioms formula

end Packing
end Exterior
