import PairTiny
namespace Envelope
namespace HistoryPairProbe
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine
variable {F f D : Nat → Nat} {C : Nat} {U : Extension}

open Attached.Fork HistoryAcyclic

theorem branching (l : 2≤C) (e : 2≤k) (b : 2≤n) (p : Active P)
    (t : Capped C d k m n Q P) : 2≤m := by
  apply Classical.byContradiction
  intro z
  obtain ⟨w,f,a⟩ := p
  have h : Ceiling C V short := by
    rintro x c _ ⟨i,g⟩
    apply Nat.le_trans ((Copies.shortest ⟨i,g⟩).2 i g)
    unfold Attached.Fork.short at g;omega
  have g : Ceiling C V (Attached.twice short) := by
    rintro x c _ ⟨i,t⟩
    apply Nat.le_trans ((Copies.shortest ⟨i,t⟩).2 i t)
    obtain ⟨j,y,rfl⟩ := t
    unfold Attached.Fork.short at y;omega
  have fit : Fits k V := ⟨[0,1],by simp;omega,fun i h => by simp;unfold V at h;omega⟩
  have r := t _ _ _ _ fit hb gb hu gu h g (fun w p =>
    HistoryHorizon.restrict (HistoryJoin.raise (show m≤1 by omega)
      (HistoryBoth.doubled (Q:=Q) w p))) _ f
  exact HistoryBoth.changed a ((HistoryJoin.complete hb gb b).mp r)

theorem law :
    Capped C d k m n pairTest pairTest ↔
    k<2 ∨ n<2 ∨ C<2 ∨ (2≤m ∧ 2*C+1≤d) := by
  constructor
  · intro t
    by_cases a : k<2
    · exact .inl a
    by_cases b : n<2
    · exact .inr (.inl b)
    by_cases c : C<2
    · exact .inr (.inr (.inl c))
    have p : Active pairTest :=
      ⟨[0,1],by simp [HistoryAcyclic.pairTest,listed],mixedLaw.mp (by decide)⟩
    exact .inr (.inr (.inr ⟨branching (by omega) (by omega) (by omega) p t,
      HistoryPairCost.pair (by omega) (by omega) (by omega) t⟩))
  rintro (a|a|a|⟨a,b⟩)
  · intro I H G B i h g u v _ _ _ w p
    exact trivialCap (m:=0) (Q:=fun _ => False) (P:=pairTest) a _ _ _ _ i h g u v
      (fun _ p => p.elim) w p
  · intro I H G B i h g u v _ _ f w p
    have j : w=[0,1] := List.mem_singleton.mp p
    subst w
    exact HistoryJoin.raise (by omega) (HistoryPairProbe.unary h g u v (f _ p))
  · intro I H G B i h g u v r s f w p
    have j : w=[0,1] := List.mem_singleton.mp p
    subst w
    have t := tiny h g u v (f _ p) r s (by omega)
    exact fun E a b c _ => t E a b c
  by_cases e : 2≤d
  · exact HistoryPairProbe.upper a b e
  intro I H G B i h g u v r s f w p
  have j : w=[0,1] := List.mem_singleton.mp p
  subst w
  have t := tiny h g u v (f _ p) r s (by omega)
  exact fun E a b c _ => t E a b c

#print axioms branching
#print axioms law
end HistoryPairProbe
end Envelope
