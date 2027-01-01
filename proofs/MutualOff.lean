import MutualCore
namespace Envelope
namespace HistoryMutual
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp
variable {on detour : Bool}

theorem hit (p : Mark w a b) :
    Best (denseRow w true) w (center w) (w.length*base w) := by
  have t := HistoryCover.hit (w:=w) ⟨a,p.1,b,p.2.1,p.2.2⟩
  refine ⟨add t.1,fun i n s => ?_⟩
  by_cases l : n<toll w
  · exact t.2 i n (low s l)
  exact .inl (by unfold toll at l;omega)

theorem change (p : Mark w a b) :
    Picks (denseRow w true) w (center w) ∧ ¬Picks (denseRow w false) w (center w) := by
  refine ⟨⟨HistoryShape.two ⟨a,p.1,b,p.2.1,p.2.2⟩,_,hit p⟩,?_⟩
  rintro ⟨_,_,h⟩
  obtain ⟨_,q⟩ := Copies.common (centerSum h.1) _ p.1
  exact Bool.false_ne_true ((centerRow p.1).mp q).1

theorem forced (s : v⊆w) (h : Best (denseRow w true) v (center w) n) :
    Ratio v w :=
  HistoryCover.forced s ⟨centerSum h.1,fun _ _ t => h.2 _ _ (add t)⟩

theorem keep (z : c≠center w) :
    Sum (denseRow w true) v c n ↔ Sum (denseRow w false) v c n := by
  induction v generalizing n with
  | nil => rfl
  | cons i v ih => simp only [Sum,ih,denseRow,menu,z,false_and,and_false,false_or]

theorem extend (q : Sum (denseRow w false) v c n) : Sum (denseRow w true) v c n := by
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

theorem off (s : v⊆w) (z : ¬Ratio v w) :
    Exact (denseRow w true) (denseRow w false) v := by
  have t : ∀ i m, Best (denseRow w true) v i m → Best (denseRow w false) v i m := by
    intro i m q
    have e : i≠center w := by intro y;subst i;exact z (forced s q)
    exact ⟨(keep e).mp q.1,fun _ _ u => q.2 _ _ (extend u)⟩
  intro i m
  refine ⟨t i m,fun h => ?_⟩
  obtain ⟨j,n,r⟩ := attain (extend h.1)
  obtain ⟨rfl,rfl⟩ := unique h (t j n r)
  exact r

#print axioms hit
#print axioms change
#print axioms forced
#print axioms keep
#print axioms extend
#print axioms off
end HistoryMutual
end Envelope
