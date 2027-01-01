import ReferenceBound
namespace Envelope
namespace HistoryPeak
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents HistoryReference
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def bare (I : Nat → Prop) (r : Nat → Nat) :=
  model I r (fun a b => a+1=b)

def peak (I : Nat → Prop) (r : Nat → Nat) (n : Nat) :=
  model I r (fun a b => a+1=b ∨ a+3=n ∧ a+2=b)

def hint (F r : Nat → Nat) (n : Nat) : Hints :=
  fun x => if r x+3=n then some (F (n-1)) else none

theorem bareOK (h : Names I B n F r) :
    Line I B r (bare I r) ∧ Sparse I r (bare I r) ∧
    Describes I r (bare I r) (fun _ => none) := by
  refine ⟨line h (fun _ => rfl),?_,?_⟩
  · intro x y z _ a _ b _
    have := a.2.2.2
    omega
  intro x _ y
  exact iff_of_false (by simp) (fun ⟨a,b⟩ => by have := a.2.2.2;omega)

theorem peakOK (h : Names I B n F r) :
    Line I B r (peak I r n) ∧ Sparse I r (peak I r n) ∧
    Describes I r (peak I r n) (hint F r n) := by
  have one : Describes I r (peak I r n) (hint F r n) := by
    intro x p y
    constructor
    · unfold hint
      split
      · next e =>
        intro z
        cases z
        obtain ⟨q,u⟩ := h.1 (n-1) (by omega)
        exact ⟨⟨p,q,by omega,.inr ⟨e,by omega⟩⟩,by omega⟩
      simp
    rintro ⟨⟨_,q,_,u⟩,w⟩
    unfold hint
    rw [ite_eq_left (by omega : r x+3=n),show n-1=r y by omega,(h.2 _ q).2.1]
  refine ⟨line h (fun _ => .inl rfl),?_,one⟩
  intro x y z p a b u w
  exact Option.some.inj (((one _ p _).mpr ⟨a,u⟩).symm.trans ((one _ p _).mpr ⟨b,w⟩))

#print axioms bareOK
#print axioms peakOK
end HistoryPeak
end Envelope
