import IncidenceLower
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}
namespace Plane
variable {p u v z r s : Nat}

def Prime (p : Nat) := 2≤p ∧ ∀ d, d∣p → 1<d → p≤d

theorem multiple (B : Nat) : ∃ n, 0<n ∧ ∀ i, 0<i → i≤B → i∣n := by
  induction B with
  | zero => exact ⟨1,by omega,by intros;omega⟩
  | succ B ih =>
    obtain ⟨n,a,b⟩ := ih
    refine ⟨(B+1)*n,Nat.mul_pos (by omega) a,?_⟩
    intro i p q
    by_cases h : i=B+1
    · subst i;exact Nat.dvd_mul_right _ _
    exact Nat.dvd_trans (b i p (by omega)) (Nat.dvd_mul_left _ _)

theorem unbounded (B : Nat) : ∃ p, B<p ∧ Prime p := by
  obtain ⟨n,h,t⟩ := multiple B
  obtain ⟨p,⟨a,b⟩,g⟩ := least (p:=fun d => 1<d ∧ d∣n+1) ⟨n+1,by omega,Nat.dvd_refl _⟩
  refine ⟨p,?_,a,fun d e v => g d ⟨v,Nat.dvd_trans e b⟩⟩
  apply Nat.lt_of_not_ge
  intro q
  have u := Nat.dvd_one.mp ((Nat.dvd_add_iff_right (t p (by omega) q)).mpr b)
  omega

theorem coprime (h : Prime p) (a : 0<d) (b : d<p) : Nat.Coprime p d := by
  unfold Nat.Coprime
  have u := Nat.gcd_pos_of_pos_left d (show 0<p by have := h.1; omega)
  have v := Nat.le_of_dvd a (Nat.gcd_dvd_right p d)
  have := h.2 _ (Nat.gcd_dvd_left p d)
  omega

theorem cancel (e : (x+a)%p=(y+a)%p) : x%p=y%p := by
  obtain ⟨b,c,g⟩ := Nat.mod_eq_mod_iff.mp e
  exact Nat.mod_eq_mod_iff.mpr ⟨b,c,by omega⟩

theorem inj (h : Prime p) (a : 0<d) (b : d<p) (l : x<p) (r : y<p)
    (t : d*x%p=d*y%p) : x=y := by
  have impossible (x y : Nat) (l : x<p) (s : y<x) (t : d*x%p=d*y%p) : False := by
    have g : (d*(x-y)+d*y)%p=(0+d*y)%p := by
      rw [← Nat.mul_add,Nat.sub_add_cancel (Nat.le_of_lt s),Nat.zero_add];exact t
    have u := cancel g
    rw [Nat.zero_mod] at u
    have v := Nat.le_of_dvd (show 0<x-y by omega)
      ((coprime h a b).dvd_of_dvd_mul_left (Nat.dvd_of_mod_eq_zero u))
    omega
  exact Nat.le_antisymm (Nat.le_of_not_gt (fun z => impossible x y l z t))
    (Nat.le_of_not_gt (fun z => impossible y x r z t.symm))

#print axioms unbounded
#print axioms inj
end Plane
end Incidence
end Rewire
end Envelope
