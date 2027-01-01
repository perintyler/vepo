import PeakMoment
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}
namespace Peak
variable {xs ys : Word}

theorem concentration (r : Thin n R) (g : Degree n d R) (a : xs.Nodup)
    (p : ∀ i∈xs, i<n) (l : 0<t) :
    2*t*(xs.length*d) ≤ xs.length*d+xs.length*xs.length+(neighbors n R xs).length*(t*t) := by
  let ys := neighbors n R xs
  have u : ys.Nodup := distinct List.nodup_range _
  have v : ∀ j∈ys, j<n := fun _ m => (neighbor.mp m).1
  have h := firstBound (ys:=ys) g p (fun i h j q b => neighbor.mpr ⟨q,i,h,b⟩)
  have s := secondBound r a p u v
  have z := moments R xs ys t
  obtain ⟨e,k⟩ := Nat.exists_eq_add_of_le h
  have j := Nat.le_mul_of_pos_left e (show 0<2*t by omega)
  rw [k,Nat.mul_add] at z
  rw [k] at s
  unfold ys at *
  omega

theorem many (r : Thin (d*d) R) (g : Degree (d*d) d R) (a : xs.Nodup)
    (p : ∀ i∈xs, i<d*d) (l : 0<t) (s : xs.length=t*d) :
    t*(d*d)≤d*d + t*(neighbors (d*d) R xs).length := by
  have w := concentration r g a p l
  rw [s] at w
  generalize (neighbors (d*d) R xs).length=y at *
  apply Nat.le_of_mul_le_mul_left _ l
  rw [Nat.mul_add]
  have u : 2*t*(t*d*d)=2*(t*(t*(d*d))) := by ac_rfl
  have v : t*d*(t*d)=t*(t*(d*d)) := by ac_rfl
  have b : y*(t*t)=t*(t*y) := by ac_rfl
  rw [u,v,b,Nat.mul_assoc t d d] at w
  omega

theorem peak (r : Thin (d*d) R) (g : Degree (d*d) d R) (z : 2≤d)
    (l : 0<t) (b : t*t≤d) (w : Trail (d*d) m (start (d*d) R) (finish (d*d) R)) :
    2*t*(d*d) ≤ t*m+2*(d*d) := by
  have h := Nat.le_trans (Nat.le_mul_of_pos_left t l) b
  obtain ⟨G,u,v,e⟩ := threshold (k:=t*d) r rfl w
    (by rw [beginCount g z];omega) (by rw [endCount];exact Nat.mul_le_mul_right _ h)
  have y := many r g (nodup _ _) (fun _ p => (mem.mp p).1) l e
  have x := Nat.mul_le_mul_left t (capacity r v u)
  rw [e,Nat.mul_add,Nat.mul_add t m,← Nat.mul_assoc t t d] at x
  have := Nat.mul_le_mul_right d b
  rw [Nat.mul_assoc]
  omega

#print axioms peak
end Peak
end Incidence
end Rewire
end Envelope
