import PairTestCost
namespace Envelope
namespace HistoryPairProbe
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

theorem reverse (h : Best H [x,y] c n) : Best H [y,x] c n := by
  have rev : ∀ {x y c n}, Sum H [x,y] c n → Sum H [y,x] c n := by
    intro x y c n t
    obtain ⟨i,j,p,q,rfl⟩ := HistoryPairCost.split t
    rw [Nat.add_comm]
    exact pairSum q p
  exact ⟨rev h.1,fun _ _ t => h.2 _ _ (rev t)⟩

theorem cap (l : Ceiling C I H) (p : I x) (q : I y) (h : Best H [x,y] c n) :
    n≤2*C := by
  obtain ⟨_,_,u,v,_⟩ := HistoryPairCost.split h.1
  have a := Copies.shortest ⟨_,u⟩
  have b := Copies.shortest ⟨_,v⟩
  have f := l _ _ p ⟨_,u⟩
  have g := l _ _ q ⟨_,v⟩
  have e := h.2 _ _ (pairSum a.1 b.1)
  unfold Before at e
  omega

theorem resolve (h : Bound I H B) (g : Bound I G B) (u : UnitRows I H) (v : UnitRows I G)
    (a : Limited d 2 I H G [0,1]) (p : I x) (q : I y) (z : c≠x)
    (b : Best H [x,y] c n) (f : Best G [x,y] c t) (l : n<d) (e : t<d) : n=t := by
  by_cases m : n=t
  · exact m
  let j := if c<x then min n t else min n t+1
  have k : j<d := by unfold j;split <;> omega
  have := HistoryPairProbe.compare h g u v a p q z b f k
  unfold j Before at this
  split at this <;> omega

#print axioms reverse
#print axioms cap
#print axioms resolve
end HistoryPairProbe
end Envelope
