import RatioVariance
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Mean
variable {w : X → Int} {r : Int}

namespace Ratio
variable {a c t s q : Int}

theorem sufficient (v : 0<xs.length) (p : 0<n) (u : ∀ x, 0≤w x)
    (l : 0<a) (h : 0<c) (r : ∀ x∈xs, a≤w x ∧ w x≤c)
    (budget : 12*(c-a)*(c-a)≤(n:Int)*(a*c)) : accurate xs w n := by
  apply varianceLaw v p u
  have m := kantorovich l h (Int.natCast_nonneg xs.length) (interval r)
  have w0 := positive xs u
  have y := Int.mul_le_mul_of_nonneg_right budget (Int.mul_nonneg w0 w0)
  apply Int.le_of_mul_le_mul_left (a:=a*c) _ (Int.mul_pos l h)
  grind

def lo (T k b : Nat) := ((T-k:Nat):Int)^b
def hi (T b : Nat) := lo T 1 b

variable [DecidableEq X]

theorem ranges (u : Bounded xs k) :
    ∀ z∈report xs, lo xs.length k b≤score xs.length b z ∧ score xs.length b z≤hi xs.length b := by
  intro z m
  obtain ⟨p,a,rfl⟩ := List.mem_map.mp m
  have h := List.fst_mem_of_mem_zipIdx a
  have := u _ h
  have := List.count_pos_iff.mpr h
  unfold score lo hi
  dsimp only [lo]
  exact ⟨power (by omega) (by omega) _,power (by omega) (by omega) _⟩

theorem upper (u : Bounded xs k) (t : k<xs.length) (p : 0<n)
    (h : 12*(hi xs.length b-lo xs.length k b)*(hi xs.length b-lo xs.length k b)≤
      (n:Int)*(lo xs.length k b * hi xs.length b)) :
    succeeds (report xs) n [()] (estimate xs.length b n) (gain xs b) := by
  obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil xs (by intro e;rw [e,List.length_nil] at t;omega)
  have := u x m
  have := List.count_pos_iff.mpr m
  have e := sufficient (w:=score xs.length b) (by rw [reportLength];omega) p
    (fun _ => Int.pow_nonneg (by omega)) (Int.pow_pos (by omega))
    (Int.pow_pos (by omega)) (ranges u) h
  unfold accurate at e
  rw [reportLength,expected] at e
  simpa only [succeeds,failures,estimate,add,Int.add_zero,List.length_cons,List.length_nil,
    reportLength,Int.natCast_succ,Int.natCast_zero,Int.zero_add,Int.one_mul] using e

#print axioms upper
end Ratio
end Mean
end Marginal
end Occupancy
