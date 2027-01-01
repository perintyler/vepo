import PairResolve
namespace Envelope
namespace HistoryPairProbe
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

theorem recover (h : Bound I H B) (g : Bound I G B) (u : UnitRows I H) (v : UnitRows I G)
    (a : Limited d 2 I H G [0,1]) (p : I x) (q : I y) (r : Ceiling C I H)
    (s : Ceiling C I G) (l : 2*C<d) (e : 2≤d) (b : Best H [x,y] c n) :
    Best G [x,y] c n := by
  let F := fun i : Nat => if i=0 then x else y
  have z : [0,1].map F=[x,y] := by simp [F]
  have m : Mixed [0,1] := mixedLaw.mp (by decide)
  have k := HistoryHorizon.recover (by change 2≤d;exact e) h g
    (HistoryHorizon.lower (by decide) a) (.inl rfl) m F (by rw [z];simp [Over,p,q]) c
  rw [z] at k
  obtain ⟨_,t,f⟩ := k.mp ⟨by simp,n,b⟩
  have i := Nat.lt_of_le_of_lt (HistoryPairProbe.cap r p q b) l
  have j := Nat.lt_of_le_of_lt (HistoryPairProbe.cap s p q f) l
  suffices w : n=t from w.symm ▸ f
  by_cases a' : c=x
  · by_cases b' : c=y
    · subst x y
      have p₁ := b.2 _ _ (pairSum (u.refl _ p) (u.refl _ p))
      have p₂ := f.2 _ _ (pairSum (v.refl _ p) (v.refl _ p))
      unfold Before at *
      omega
    exact resolve h g u v a q p b' (HistoryPairProbe.reverse b) (HistoryPairProbe.reverse f) i j
  exact resolve h g u v a p q a' b f i j

#print axioms recover
end HistoryPairProbe
end Envelope
