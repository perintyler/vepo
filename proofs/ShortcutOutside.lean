import ShortcutGraph
namespace Envelope
namespace HistoryShortcuts
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def tag (r : Nat → Nat) (x y : Nat) := (min (r x) (r y),max (r x) (r y))

theorem common (h : Names I B n F r) (a : i+1<j) (p : I x) (q : I y)
    (w : tag r x y≠(i,j)) :
    ∃ c m, Best (row I (saturated I r)) [x,y] c m ∧
      Best (row I (HistoryShortcuts.remove I r i j)) [x,y] c m := by
  have s : Line I B r (saturated I r) := line h (fun _ => trivial)
  have t := alt h a
  rcases Nat.lt_trichotomy (r x) (r y) with l|l|l
  · have z : x≠y := by rintro rfl;omega
    have b : (r x,r y)≠(i,j) := by
      simpa [tag,Nat.min_eq_left (Nat.le_of_lt l),Nat.max_eq_right (Nat.le_of_lt l)] using w
    exact ⟨y,1,(HistoryClosed.edge s.2.1 p q z).mp ⟨p,q,l,trivial⟩,
      (HistoryClosed.edge t.2.1 p q z).mp ⟨p,q,l,b⟩⟩
  · have z : x=y := (h.2 _ p).2.1.symm.trans ((congrArg F l).trans (h.2 _ q).2.1)
    subst y
    exact ⟨x,0,HistoryPairProbe.self (Rewire.units ..) p,HistoryPairProbe.self (Rewire.units ..) p⟩
  have z : y≠x := by rintro rfl;omega
  have b : (r y,r x)≠(i,j) := by
    simpa [tag,Nat.min_eq_right (Nat.le_of_lt l),Nat.max_eq_left (Nat.le_of_lt l)] using w
  exact ⟨x,1,HistoryPairProbe.reverse ((HistoryClosed.edge s.2.1 q p z).mp ⟨q,p,l,trivial⟩),
    HistoryPairProbe.reverse ((HistoryClosed.edge t.2.1 q p z).mp ⟨q,p,l,b⟩)⟩

#print axioms common
end HistoryShortcuts
end Envelope
