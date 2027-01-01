import PairRecover
namespace Envelope
namespace HistoryPairProbe
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

theorem face (j : Face [0,1] w) (m : Mixed w) : w=[0,1] := by
  rcases j with h|⟨P,rfl⟩
  · exact h
  have t := HistoryShape.two m
  rw [show [0,1].eraseDups=([0,1] : Word) by decide] at *
  cases a : P 0 <;> cases b : P 1 <;> simp [a,b] at *

theorem full (h : Bound I H B) (g : Bound I G B) (u : UnitRows I H) (v : UnitRows I G)
    (a : Limited d 2 I H G [0,1]) (r : Ceiling C I H) (s : Ceiling C I G)
    (l : 2*C<d) (e : 2≤d) : Seen I H G [0,1] := by
  have m : Mixed [0,1] := mixedLaw.mp (by decide)
  apply HistoryShape.sound m
  refine ⟨HistoryHorizon.diagonalReach (by change 2≤d;exact e) h g m
    (HistoryHorizon.lower (by decide) a),?_⟩
  intro w j b F o c n
  rw [HistoryPairProbe.face j b] at o ⊢
  have p : I (F 0) := o _ (List.mem_map_of_mem (by simp))
  have q : I (F 1) := o _ (List.mem_map_of_mem (by simp))
  exact ⟨HistoryPairProbe.recover h g u v a p q r s l e,
    HistoryPairProbe.recover g h v u (HistorySpan.swap a) p q s r l e⟩

theorem upper (a : 2≤m) (l : 2*C<d) (e : 2≤d) :
    Capped C d k m n HistoryAcyclic.pairTest HistoryAcyclic.pairTest := by
  intro I H G B i h g u v r s f w p
  have j : w=[0,1] := List.mem_singleton.mp p
  subst w
  have t := HistoryPairProbe.full h g u v (HistoryHorizon.lower a (f _ p)) r s l e
  exact fun E a b c _ => t E a b c

#print axioms face
#print axioms full
#print axioms upper
end HistoryPairProbe
end Envelope
