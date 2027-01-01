import CoverWords
namespace Envelope
namespace HistoryCover
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape FixedProbe

theorem permSum (r : u.Perm v) : Sum H u c n ↔ Sum H v c n := by
  induction r generalizing n with
  | nil => rfl
  | cons _ _ ih => simp only [Sum,ih]
  | swap =>
    constructor <;> rintro ⟨a,_,p,⟨b,t,q,d,rfl⟩,rfl⟩ <;>
      exact ⟨b,a+t,q,⟨a,t,p,d,rfl⟩,by omega⟩
  | trans _ _ h t => exact h.trans t

theorem permBest (r : u.Perm v) : Best H u c n ↔ Best H v c n := by
  simp only [Best,permSum r]

theorem repeatedBest (z : 0<k) : Best H (many v k) c (k*n) ↔ Best H v c n := by
  constructor
  · rintro ⟨s,q⟩
    obtain ⟨j,p,l⟩ := unscale z s
    have a := q c _ (repeatedSum p k)
    have e : n=j := Nat.eq_of_mul_eq_mul_left z (by unfold Before at a;omega)
    subst j
    refine ⟨p,fun i t b => ?_⟩
    rcases q i _ (repeatedSum b k) with y|⟨y,r⟩
    · exact .inl (Nat.lt_of_mul_lt_mul_left y)
    exact .inr ⟨Nat.eq_of_mul_eq_mul_left z y,r⟩
  rintro ⟨p,q⟩
  refine ⟨repeatedSum p k,fun i t b => ?_⟩
  obtain ⟨j,r,l⟩ := unscale z b
  rcases q i _ r with y|⟨y,a⟩
  · exact .inl (Nat.lt_of_lt_of_le (Nat.mul_lt_mul_of_pos_left y z) l)
  subst j
  unfold Before;omega

theorem carry (r : Ratio u v) (p : 0<u.length) (q : 0<v.length)
    (b : Best H v c n) : ∃ j, Best H u c j ∧ v.length*j=u.length*n := by
  have t := (permBest (cross.mp r)).mpr ((repeatedBest p).mpr b)
  obtain ⟨j,s,l⟩ := unscale q t.1
  have a := t.2 _ _ (repeatedSum s _)
  have e : v.length*j=u.length*n := by unfold Before at a;omega
  exact ⟨j,(repeatedBest q).mp (by rw [e];exact t),e⟩

#print axioms permBest
#print axioms repeatedBest
#print axioms carry
end HistoryCover
end Envelope
