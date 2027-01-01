import MixLaw
namespace Envelope
namespace Mixture
open Cells Copies
variable {I : Nat → Prop} {H G A : Row} {j x n m p q B : Nat} {w : Word}

def Rigid (I : Nat → Prop) (H G : Row) :=
  ∀ x j, Used I H x j → dist H x j = dist G x j

def upper (H G : Row) (x j n : Nat) :=
  Reach H x j ∧ Reach G x j ∧ dist H x j ≤ n ∧ dist G x j ≤ n

theorem left : Delay I H (upper H G) :=
  fun _ _ _ _ m => ⟨_,(shortest m.1).1,m.2.2.1⟩

theorem right : Delay I G (upper H G) :=
  fun _ _ _ _ m => ⟨_,(shortest m.2.1).1,m.2.2.2⟩

theorem later (d : Delay I H A) (o : I x) (a : A x j n) : dist H x j ≤ n := by
  obtain ⟨m,h,t⟩ := d _ o _ _ a
  exact Nat.le_trans ((shortest (show Reach H x j from ⟨m,h⟩)).2 _ h) t

theorem share (h : Bound I H B) (g : Bound I G B) (t : Substitutable I H G) :
    (∃ A, Bound I A B ∧ Delay I H A ∧ Delay I G A ∧ Substitutable I H A) ↔
      Rigid I H G := by
  obtain ⟨r,e⟩ := (Duel.history h g).mp t
  constructor
  · rintro ⟨A,b,d,f,s⟩ x j a
    have l := ((Cells.history h b d).mp s).2 x j a
    have y := (Duel.history h b).mp s
    have z : Pure I G A := fun _ o m i n => (e _ o m i n).symm.trans (y.2 _ o m i n)
    have w := necessary f z _ _ ((invariant e).mp a)
    exact Nat.le_antisymm (later d (visible a) w) (later f (visible a) l)
  intro u
  have b : Bound I (upper H G) B := by
    refine ⟨h.visible,?_⟩
    rintro x i _ ⟨⟨m,a⟩,_⟩
    exact h.row x i m a
  refine ⟨_,b,left,right,(Cells.history h b left).mpr ⟨?_,?_⟩⟩
  · exact fun x i a c => ⟨fun z =>
      ⟨_,z,(r _ _ a c).mp z,Nat.le_max_left ..,Nat.le_max_right ..⟩,fun ⟨_,m,_⟩ => m⟩
  intro x i a
  exact ⟨reached a,reached ((invariant e).mp a),Nat.le_refl _,Nat.le_of_eq (u _ _ a).symm⟩

theorem obstruct (h : Bound I H B) (g : Bound I G B) (t : Substitutable I H G)
    (p0 : 0<p) (q0 : 0<q) (a : Used I H x j)
    (e : dist H x j + 1 = dist G x j ∨ dist G x j + 1 = dist H x j) :
    ¬∃ A, Bound I A B ∧ Above I p q H G A ∧ Substitutable I H A := by
  rw [existence h g t (by omega)]
  intro b
  obtain ⟨n,f⟩ := b _ _ a
  unfold weight at f
  have z (m : Nat) (s : (p+q)*m < (p+q)*n) (l : (p+q)*n < (p+q)*(m+1)) : False := by
    have := Nat.lt_of_mul_lt_mul_left s
    have := Nat.lt_of_mul_lt_mul_left l
    omega
  rcases e with e|e
  · rw [← e,Nat.mul_add,Nat.mul_one] at f
    exact z (dist H x j) (by rw [Nat.add_mul,← f];omega)
      (by rw [Nat.mul_add,Nat.mul_one,Nat.add_mul p q (dist H x j),← f];omega)
  rw [← e,Nat.mul_add,Nat.mul_one] at f
  exact z (dist G x j) (by rw [Nat.add_mul,← f];omega)
    (by rw [Nat.mul_add,Nat.mul_one,Nat.add_mul p q (dist G x j),← f];omega)

#print axioms share
#print axioms obstruct
end Mixture
end Envelope
