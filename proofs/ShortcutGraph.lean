import ShortcutScan
namespace Envelope
namespace HistoryShortcuts
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def model (I : Nat → Prop) (r : Nat → Nat) (P : Nat → Nat → Prop) (x y : Nat) :=
  I x ∧ I y ∧ r x<r y ∧ P (r x) (r y)

theorem rise {P : Nat → Nat → Prop} (a : Route (model I r P) x y k) :
    r x+k≤r y := by
  induction a with
  | self => omega
  | step b _ ih => have := b.2.2.1;omega

theorem line {P : Nat → Nat → Prop} (h : Names I B n F r) (a : ∀ i, P i (i+1)) :
    Line I B r (model I r P) := by
  refine ⟨⟨fun _ p => (h.2 _ p).2.2,?_⟩,?_,fun _ _ _ b => b.2.1,
    fun _ _ _ _ b => b.2.2.1,?_⟩
  · exact fun _ _ b => ⟨(h.2 _ b.1).2.2,(h.2 _ b.2.1).2.2⟩
  · intro i k b
    have := rise b
    omega
  intro x y p q e
  exact ⟨p,q,by omega,by rw [← e];exact a _⟩

def saturated (I : Nat → Prop) (r : Nat → Nat) := model I r (fun _ _ => True)

def remove (I : Nat → Prop) (r : Nat → Nat) (i j : Nat) :=
  model I r (fun x y => (x,y)≠(i,j))

theorem alt (h : Names I B n F r) (a : i+1<j) :
    Line I B r (HistoryShortcuts.remove I r i j) := by
  apply line h
  intro k;change (k,k+1)≠(i,j)
  simp;omega

#print axioms rise
#print axioms line
#print axioms alt
end HistoryShortcuts
end Envelope
