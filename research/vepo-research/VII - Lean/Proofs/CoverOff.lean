import CoverTies
namespace Envelope
namespace HistoryCover
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape FixedProbe

theorem keep (z : c≠center w) :
    Sum (menu w true) v c n ↔ Sum (menu w false) v c n := by
  induction v generalizing n with
  | nil => rfl
  | cons i v ih => simp only [Sum,ih,menu,z,false_and,and_false,false_or]

theorem extend (q : Sum (menu w false) v c n) : Sum (menu w true) v c n := by
  induction v generalizing n with
  | nil => exact q
  | cons x v ih =>
    obtain ⟨a,b,⟨p,t⟩,r,rfl⟩ := q
    refine ⟨_,_,⟨p,?_⟩,ih r,rfl⟩
    rcases t with t|⟨u,_⟩|t
    · exact .inl t
    · contradiction
    exact .inr (.inr t)

theorem retain (s : v⊆w) (z : ¬Ratio v w) (b : Best (menu w true) v c n) :
    Best (menu w false) v c n := by
  have e : c≠center w := by intro h;subst c;exact z (forced s b)
  exact ⟨(keep e).mp b.1,fun _ _ u => b.2 _ _ (extend u)⟩

theorem off (s : v⊆w) (z : ¬Ratio v w) :
    Exact (menu w true) (menu w false) v := by
  intro c n
  refine ⟨retain s z,fun b => ?_⟩
  obtain ⟨i,j,t⟩ := attain (extend b.1)
  obtain ⟨rfl,rfl⟩ := unique b (retain s z t)
  exact t

#print axioms retain
#print axioms off
end HistoryCover
end Envelope
