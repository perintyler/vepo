import UnknownFork
namespace Envelope
namespace HistoryUnknown
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def Complete (C d : Nat) :=
  ∀ (I : Nat → Prop) H G B, Bound I H B → Bound I G B → UnitRows I H → UnitRows I G →
    Ceiling C I H → Ceiling C I G →
    (Seen I H G [0,1] ↔ Leaves.ReachEq I H G ∧ Sweep d B I H G)

theorem law : HistoryUnknown.Complete C d ↔ C=0 ∨ 2*C+2≤d := by
  constructor
  · intro f
    apply Classical.byContradiction
    intro z
    have l : 0<C := by omega
    obtain ⟨h,u,r⟩ := independent (C:=C)
    have g := HistoryDeep.bound C C
    have v := HistoryDeep.unit l l
    obtain ⟨s,t⟩ := forkBox (C:=C)
    have a := (f _ _ _ _ h g u v r s).mpr ⟨t,blind l (by omega)⟩
    have e : C=0 ∨ 2*C+2≤2*C+2 := .inr (Nat.le_refl _)
    have b := ((HistoryUnknown.key h g u v (cover r e u) (cover s e v)).mp a).2
    have p : Visible 0 := by simp [Visible]
    have q : Visible 1 := by simp [Visible]
    have m := (chainLaw h g u v p q).mp (b _ _ p q) 2 (C+C)
      (by simp [Shows,HistoryPairRead.length,HistoryPairRead.offset];omega)
    exact Nat.zero_ne_one (noPrice (m.mpr (HistoryDeep.pair C C))).1
  intro t I H G B h g u v l r
  exact HistoryUnknown.key h g u v (cover l t u) (cover r t v)

theorem exampleLaw : ¬HistoryUnknown.Complete 1 3 ∧ HistoryUnknown.Complete 1 4 ∧
    HistoryUnknown.Complete 0 0 := by
  rw [law,law,law]
  decide +kernel

#print axioms law
#print axioms exampleLaw
end HistoryUnknown
end Envelope
