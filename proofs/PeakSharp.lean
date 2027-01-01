import PeakNear
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}
namespace Peak
variable {xs ys : Word}

open Plane

def Full (n : Nat) (E : Graph) := Limit n n E ∧ ∀ m, Limit n m E → n≤m

theorem full (g : Limit n n E) (h : ∀ i<n, Relay n E (cutoff n+i)) : Full n E := by
  refine ⟨g,?_⟩
  rintro m ⟨xs,l,t⟩
  have p : List.range' (cutoff n) n ⊆ xs := by
    intro x u
    obtain ⟨i,v,rfl⟩ := List.mem_range'.mp u
    rw [Nat.one_mul]
    exact t _ (h _ v)
  have := (List.nodup_range' 1).length_le_of_subset p
  rw [List.length_range'] at this
  omega

theorem ends {p : Nat} (h : Prime p) :
    Full (p*p) (start (p*p) (hits p)) ∧ Full (p*p) (finish (p*p) (hits p)) := by
  have z : 0<p := by have := h.1;omega
  constructor
  · apply full (endpoint _ _).1
    intro i a
    obtain ⟨l,_,v⟩ := coords (i:=i) z z
    exact ⟨i,a,_,l,.inr (.inl ⟨i,a,i,a,rfl,rfl,rfl⟩),
      .inr (.inr ⟨i,a,_,l,rfl,rfl,v⟩)⟩
  apply full (endpoint _ _).2
  intro j b
  have a : j%p<p*p := Nat.lt_of_lt_of_le (Nat.mod_lt _ z) (Nat.le_mul_of_pos_left _ z)
  have v : hits p (j%p) j := by
    unfold hits Plane.eval
    simp [Nat.div_eq_of_lt (Nat.mod_lt j z)]
  exact ⟨_,a,j,b,.inr (.inl ⟨_,a,j,b,rfl,rfl,v⟩),
    .inr (.inr ⟨j,b,j,b,rfl,rfl,rfl⟩)⟩

theorem sharp (B q : Nat) (l : 0<q) :
    ∃ n E F, B<n ∧ Full n E ∧ Full n F ∧
      Toggles (vis n) (base n+n) DAG E F ∧ Trail n (2*n) E F ∧
      ∀ m, Trail n m E F → 2*q*n≤q*m+n := by
  obtain ⟨p,u,h⟩ := unbounded (B+(2*q)*(2*q))
  have a := size h
  refine ⟨p*p,_,_,by omega,(ends h).1,(ends h).2,Incidence.feasible ..,feasible ..,?_⟩
  intro m w
  have t := peak (thin h) (degree h) h.1 (t:=2*q) (by omega) (by omega) w
  simp only [Nat.mul_assoc] at t ⊢
  omega

#print axioms ends
#print axioms sharp
end Peak
end Incidence
end Rewire
end Envelope
