import PairPrice
namespace Envelope
namespace HistoryPairProbe
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

theorem price (s : Separate I H (test B x y w)) (p : I x) (q : I y)
    (r : UnitRows I H) (a : w.Nodup) (b : B∉w) (z : c≠x) (h : Best H [x,y] c n) :
    Picks (Path (test B x y w) H) [x,B] c ↔ Before n c w.length x := by
  constructor
  · rintro ⟨_,t,v,l⟩
    have j := l _ _ (rival s p r a b)
    obtain ⟨i,k,u,f,rfl⟩ := HistoryPairCost.split v
    have o := (fromOld s p).mp u
    rcases HistoryPairProbe.route s p q a b o f with ⟨d,g,m⟩|⟨d,g,m⟩
    · have := h.2 _ _ (pairSum o g)
      unfold Before at *
      omega
    have e : i≠0 := fun t => z (r.zero _ _ (t ▸ o)).symm
    unfold Before at *
    omega
  intro l
  refine ⟨by simp,n+1,HistoryPairProbe.raw s p h.1,?_⟩
  intro i k v
  obtain ⟨u,d,t,f,rfl⟩ := HistoryPairCost.split v
  have o := (fromOld s p).mp t
  rcases HistoryPairProbe.route s p q a b o f with ⟨j,g,m⟩|⟨j,g,m⟩
  · have := h.2 _ _ (pairSum o g)
    unfold Before at *
    omega
  have e : u=0 → x=i := fun t => r.zero _ _ (t ▸ o)
  unfold Before at *
  omega

#print axioms price
end HistoryPairProbe
end Envelope
