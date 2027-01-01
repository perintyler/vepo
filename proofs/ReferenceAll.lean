import ReferenceSource
namespace Envelope
namespace HistoryReference
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {P : Hints}

def collect (F : Nat → Nat) (P : Hints) (n : Nat) : Nat → Nat → List Ask
  | _,0 => []
  | i,m+1 => source F P n i ++ collect F P n (i+1) m

def certificate (F : Nat → Nat) (P : Hints) (n : Nat) := collect F P n 0 (n-2)

theorem subset (a : i≤j) (b : j<i+m) : source F P n j ⊆ collect F P n i m := by
  induction m generalizing i with
  | zero => omega
  | succ m ih =>
    intro q t
    rw [collect,List.mem_append]
    by_cases e : j=i
    · exact .inl (e ▸ t)
    exact .inr (ih (i:=i+1) (by omega) (by omega) t)

theorem law (h : Names I B n F r) (l : Line I B r A) (d : Line I B r D)
    (s : Sparse I r A) (t : Sparse I r D) (o : Describes I r A P) :
    SameBits B (row I A) (row I D) (certificate F P n) ↔
      Substitutable I (row I A) (row I D) := by
  have key := fullKey l.1 d.1 l.2.1 d.2.1 l.2.2.1 d.2.2.1
  constructor
  · intro u
    apply key.mpr
    intro x y p q z
    rw [← HistoryClosed.detect l.1 l.2.1 p q z,← HistoryClosed.detect d.1 d.2.1 p q z]
    by_cases w : r x+1<r y
    · have b := (h.2 _ q).1
      have e := bySource h l d s t o w b (fun _ m => u _ (HistoryReference.subset
        (i:=0) (m:=n-2) (by omega) (by omega) m))
      rwa [(h.2 _ p).2.1,(h.2 _ q).2.1] at e
    exact ⟨fun i => d.2.2.2.2 _ _ p q (by have := l.2.2.2.1 _ _ p q i;omega),
      fun i => l.2.2.2.2 _ _ p q (by have := d.2.2.2.1 _ _ p q i;omega)⟩
  intro e
  rw [(rows l.1 d.1 l.2.1 d.2.1 l.2.2.1 d.2.2.1).mp (key.mp e)]
  exact fun _ _ => Iff.rfl

#print axioms subset
#print axioms law
end HistoryReference
end Envelope
