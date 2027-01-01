import ShortcutOutside
namespace Envelope
namespace HistoryShortcuts
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

theorem unchanged {v : Ask} (h : Names I B n F r) (a : i+1<j)
    (p : HistoryEdgeCount.Has I B (row I (saturated I r)) f)
    (q : HistoryEdgeCount.Has I B (row I (HistoryShortcuts.remove I r i j)) g)
    (l : Allowed I v) (w : tag r v.1.1 v.1.2≠(i,j)) : f v=g v := by
  have s : Line I B r (saturated I r) := line h (fun _ => trivial)
  have t := alt h a
  obtain ⟨c,m,b,d⟩ := HistoryShortcuts.common h a l.1 l.2.1 w
  have z : SameChain v.2 B (row I (saturated I r))
      (row I (HistoryShortcuts.remove I r i j)) v.1.1 v.1.2 := by
    apply (chainLaw (Rewire.cut s.1) (Rewire.cut t.1) (Rewire.units ..)
      (Rewire.units ..) l.1 l.2.1).mpr
    intro x y _
    constructor
    · intro e;obtain ⟨rfl,rfl⟩ := unique e b;exact d
    intro e;obtain ⟨rfl,rfl⟩ := unique e d;exact b
  have e := (z _ l.2.2 (Nat.le_refl _) _).mp (p v l)
  exact (unique e.2.choose_spec (q v l).2.choose_spec).1

theorem changes (h : Names I B n F r) (a : i+1<j) (b : j<n) :
    ¬ Substitutable I (row I (saturated I r)) (row I (HistoryShortcuts.remove I r i j)) := by
  have s : Line I B r (saturated I r) := line h (fun _ => trivial)
  have t := alt h a
  intro w
  have k := (fullKey s.1 t.1 s.2.1 t.2.1 s.2.2.1 t.2.2.1).mp w
  obtain ⟨p,x⟩ := h.1 i (by omega)
  obtain ⟨q,y⟩ := h.1 j b
  have z : F i≠F j := fun e => by have := congrArg r e;omega
  have o := k _ _ p q z
  rw [← HistoryClosed.detect s.1 s.2.1 p q z,← HistoryClosed.detect t.1 t.2.1 p q z] at o
  exact (o.mp ⟨p,q,by omega,trivial⟩).2.2.2 (Prod.ext x y)

#print axioms unchanged
#print axioms changes
end HistoryShortcuts
end Envelope
