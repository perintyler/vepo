import FrontierProbe
namespace Envelope
namespace HistoryFrontier
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents HistoryReference HistoryPeak HistoryTerminal
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

theorem byWinner (h : Best H w c n) : Exact H G w ↔ Best G w c n := by
  refine ⟨fun e => (e _ _).mp h,fun g i m => ?_⟩
  constructor
  · intro a
    obtain ⟨rfl,rfl⟩ := Envelope.unique h a
    exact g
  intro a
  obtain ⟨rfl,rfl⟩ := Envelope.unique g a
  exact h

theorem check {q : Request} (h : Bound I H B) (g : Bound I G B) (f : ValidRequest I H q) :
    Accept I B G q ↔ Exact H G (q.head::q.tail) := by
  obtain ⟨a,w,o⟩ := q
  obtain ⟨p,t,e,v⟩ := f
  change Faithful H a w o at v
  change Over I w at t
  change w≠[] at e
  change (∀ u∈steps o, Pass I B G a w u) ↔ Exact H G (a::w)
  rcases o with _|⟨c,n⟩
  · change ¬ ∃ c, Picks H (a::w) c at v
    rw [steps,List.forall_mem_singleton]
    change (¬ ∃ c, Picks G (a::w) c) ↔ _
    have l : 2≤(a::w).length := by cases w <;> simp_all
    constructor
    · intro z c n
      exact iff_of_false (fun b => v ⟨_,l,n,b⟩) (fun b => z ⟨_,l,n,b⟩)
    rintro r ⟨c,_,n,b⟩
    exact v ⟨_,l,n,(r c n).mpr b⟩
  change Best H (a::w) c n at v
  have z : c<B := by
    obtain ⟨_,_,r,_⟩ := v.1
    exact (h.row _ _ _ r).2
  exact (verify g p t e z).trans (byWinner v).symm

#print axioms byWinner
#print axioms check
end HistoryFrontier
end Envelope
