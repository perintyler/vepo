import ReferenceBit
namespace Envelope
namespace HistoryReference
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def negative (F : Nat → Nat) (x : Nat) (stop : Option Nat) : Nat → Nat → List Ask
  | _,0 => []
  | i,1 => [HistoryEdgeCount.ask (x,F i)]
  | i,m+2 =>
    let tail := negative F x stop (i+2) m
    if stop=some (F (i+1)) then
      HistoryEdgeCount.ask (x,F i)::HistoryEdgeCount.ask (x,F (i+1))::tail
    else combo x (F (i+1))::tail

def skip (r : Nat → Nat) (a : Option Nat) (i : Nat) :=
  if ∃ j, a=some j ∧ i≤r j then 1 else 0

theorem lengthBound {stop : Option Nat} (h : Names I B n F r) (l : i+m≤n) :
    (negative F x stop i m).length≤(m+1)/2+skip r stop i := by
  induction i,m using negative.induct F x stop with
  | case1 => simp [negative]
  | case2 => simp [negative]
  | case3 i m e ih =>
    have q := ih (by omega)
    have y := (h.1 (i+1) (by omega)).2
    rw [negative,ite_eq_left e]
    subst stop
    simp [skip,y] at q ⊢
    omega
  | case4 i m e ih =>
    have q := ih (by omega)
    rw [negative,ite_eq_right e]
    have e : skip r stop (i+2)≤skip r stop i := by
      unfold skip
      split
      · next t =>
        obtain ⟨j,a,b⟩ := t
        rw [ite_eq_left (show ∃ j, stop=some j ∧ i≤r j from ⟨j,a,by omega⟩)];omega
      exact Nat.zero_le _
    simp only [List.length_cons]
    omega

#print axioms lengthBound
end HistoryReference
end Envelope
