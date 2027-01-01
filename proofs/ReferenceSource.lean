import ReferenceNegative
namespace Envelope
namespace HistoryReference
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def source (F : Nat → Nat) (P : Hints) (n i : Nat) :=
  match P (F i) with
  | some y => [HistoryEdgeCount.ask (F i,y)]
  | none => negative F (F i) (P (F (i+1))) (i+2) (n-(i+2))

variable {P : Hints}

theorem bySource (h : Names I B n F r) (l : Line I B r A) (d : Line I B r D)
    (s : Sparse I r A) (t : Sparse I r D) (o : Describes I r A P)
    (b : i+1<j) (a : j<n)
    (u : SameBits B (row I A) (row I D) (source F P n i)) :
    A (F i) (F j) ↔ D (F i) (F j) := by
  obtain ⟨p,z⟩ := h.1 i (by omega)
  obtain ⟨q,y⟩ := h.1 j a
  unfold source at u
  cases v : P (F i) with
  | none =>
    rw [v] at u
    have k := deny (i:=i+2) (m:=n-(i+2)) h l d s t o p v (by omega) (by omega)
      (by rw [z];exact u) j (by omega) (by omega)
    refine iff_of_false (fun e => ?_) k
    have := (o _ p _).mpr ⟨e,by omega⟩
    rw [v] at this;cases this
  | some c =>
    rw [v] at u
    obtain ⟨f,e⟩ := (o _ p c).mp v
    have w := l.2.2.1 _ _ p f
    have r' : F i≠c := fun a => by have := congrArg r a;omega
    have g := (HistoryClosed.detect d.1 d.2.1 p w r').mpr
      ((u _ (List.mem_singleton_self _)).mp ((HistoryClosed.detect l.1 l.2.1 p w r').mp f))
    constructor
    · intro x
      rw [← s _ _ _ p f x e (by omega)]
      exact g
    intro x
    rw [← t _ _ _ p g x e (by omega)]
    exact f

#print axioms bySource
end HistoryReference
end Envelope
