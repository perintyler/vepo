import MixCost
namespace Envelope
namespace Mixture
open Cells Copies
variable {I : Nat → Prop} {H G A : Row} {j x n m p q B : Nat} {w : Word}

theorem pure (t : Pure I H G) (a : Above I p q H G A) (l : 0<p+q) :
    Pure I H A ↔ Tight I p q H G A := by
  refine ⟨forced t a,fun f w o h => ?_⟩
  have left : Improves H A w := by
    intro c n s
    obtain ⟨i,m,b⟩ := attain s
    have y : Picks H w i := ⟨h,m,b⟩
    have g : Common A w i := fun x e => (f x i ⟨w,o,e,y⟩).1
    have e := (compare a o g).2.2.2.mpr (fun x k => (f x i ⟨w,o,k,y⟩).2)
    rw [← sameCost t o y,← Nat.add_mul] at e
    have u := Nat.mul_left_cancel l e
    exact ⟨i,_,realize g,by rw [← u];exact (Residual.rawCost y).2 _ _ s⟩
  have right : Improves A H w := by
    intro c n s
    obtain ⟨u,v,d,_⟩ := compare a o (common s)
    obtain ⟨i,m,b⟩ := attain (realize u)
    have y := (t _ o h _ _).mp b
    refine ⟨i,m,b.1,ordered l (b.2 _ _ (realize u)) (y.2 _ _ (realize v)) ?_⟩
    exact Nat.le_trans d (Nat.mul_le_mul_left _ (lower s))
  exact fun _ _ => ⟨transfer left right,transfer right left⟩

theorem history (u : Bound I H B) (v : Bound I G B) (z : Bound I A B)
    (t : Substitutable I H G) (a : Above I p q H G A) (l : 0<p+q) :
    Substitutable I H A ↔ Leaves.ReachEq I H A ∧ Tight I p q H G A := by
  rw [Duel.history u z,pure ((Duel.history u v).mp t).2 a l]

def Divides (I : Nat → Prop) (p q : Nat) (H G : Row) :=
  ∀ x j, Used I H x j → (p+q) ∣ weight p q H G x j

def ceiling (p q : Nat) (H G : Row) : Row := fun x j n =>
  Reach H x j ∧ Reach G x j ∧ weight p q H G x j ≤ (p+q)*n

theorem above : Above I p q H G (ceiling p q H G) := fun _ _ _ _ h => h

theorem bounded (h : Bound I H B) : Bound I (ceiling p q H G) B := by
  refine ⟨h.visible,?_⟩
  rintro x j n ⟨⟨m,e⟩,_⟩
  exact h.row x j m e

theorem present (l : 0<p+q) (f : Reach H x j) (g : Reach G x j) :
    Reach (ceiling p q H G) x j :=
  ⟨_,f,g,Nat.le_mul_of_pos_left _ l⟩

theorem ceilLaw (u : Bound I H B) (v : Bound I G B)
    (t : Substitutable I H G) (l : 0<p+q) :
    Substitutable I H (ceiling p q H G) ↔ Divides I p q H G := by
  obtain ⟨r,e⟩ := (Duel.history u v).mp t
  rw [history u v (bounded u) t above l]
  refine ⟨fun ⟨_,a⟩ x j h => ⟨_,(a x j h).2⟩,fun d => ⟨?_,?_⟩⟩
  · exact fun x j g y => ⟨fun z => present l z ((r _ _ g y).mp z),fun ⟨_,h,_⟩ => h⟩
  intro x j m
  obtain ⟨n,z⟩ := d x j m
  have a : ceiling p q H G x j n :=
    ⟨reached m,reached ((invariant e).mp m),Nat.le_of_eq z⟩
  have y := shortest (show Reach (ceiling p q H G) x j from ⟨_,a⟩)
  exact ⟨⟨_,a⟩,Nat.le_antisymm y.1.2.2 (by rw [z];exact Nat.mul_le_mul_left _ (y.2 _ a))⟩

theorem existence (u : Bound I H B) (v : Bound I G B)
    (t : Substitutable I H G) (l : 0<p+q) :
    (∃ A, Bound I A B ∧ Above I p q H G A ∧ Substitutable I H A) ↔ Divides I p q H G := by
  constructor
  · rintro ⟨A,z,a,e⟩ x j m
    exact ⟨_,(((history u v z t a l).mp e).2 x j m).2⟩
  exact fun d => ⟨_,bounded u,above,(ceilLaw u v t l).mpr d⟩

#print axioms history
#print axioms ceilLaw
#print axioms existence
end Mixture
end Envelope
