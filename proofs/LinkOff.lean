import LinkCenter
namespace Envelope
namespace HistoryDirect
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero

variable {on : Bool} {f F : Nat → Nat}

theorem keep (z : c≠center w) :
    Sum (link w a b true) v c n ↔ Sum (link w a b false) v c n := by
  induction v generalizing n with
  | nil => rfl
  | cons i v ih => simp only [Sum,ih,link,menu,z,false_and,and_false,false_or]

theorem extend (q : Sum (link w a b false) v c n) : Sum (link w a b true) v c n := by
  induction v generalizing n with
  | nil => exact q
  | cons x v ih =>
    obtain ⟨_,_,t,r,rfl⟩ := q
    refine ⟨_,_,?_,ih r,rfl⟩
    rcases t with ⟨p,u⟩|e
    · left
      refine ⟨p,?_⟩
      rcases u with h|⟨h,_⟩|h
      · exact .inl h
      · contradiction
      exact .inr (.inr h)
    exact .inr e

theorem off (p : Mark w a b) (s : v⊆w) (z : ¬Ratio v w) :
    Exact (link w a b true) (link w a b false) v := by
  have t : ∀ i m, Best (link w a b true) v i m → Best (link w a b false) v i m := by
    intro i m q
    have e : i≠center w := by intro y;subst i;exact z (forced p s q)
    exact ⟨(keep e).mp q.1,fun _ _ u => q.2 _ _ (extend u)⟩
  intro i m
  refine ⟨t i m,fun h => ?_⟩
  obtain ⟨j,n,r⟩ := attain (extend h.1)
  obtain ⟨rfl,rfl⟩ := unique h (t j n r)
  exact r

theorem reach : Off (members w) (link w a b true) (link w a b false) := by
  intro x y _ q e
  constructor <;> rintro ⟨_,t|t⟩
  · exact (e (selfOnly q t).symm).elim
  · exact ⟨_,.inr t⟩
  · exact (e (selfOnly q t).symm).elim
  exact ⟨_,.inr t⟩

#print axioms keep
#print axioms extend
#print axioms off
#print axioms reach
end HistoryDirect
end Envelope
