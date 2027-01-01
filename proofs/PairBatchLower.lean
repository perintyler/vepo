import PairBatch
namespace Envelope
namespace HistoryPairRetry
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead
variable {F f D : Nat → Nat} {C lo hi fuel e : Nat} {reply : Nat → Bool} {U : Extension}

theorem countLength (h : ∀ j∈v, e<w.count j) (a : v.Nodup) :
    v.length*(e+1)≤w.length := by
  induction v generalizing w with
  | nil => simp
  | cons j v ih =>
    let u := w.filter fun i => decide (¬(i==j)=true)
    have s : w.length=w.count j+u.length := by
      have r := List.length_eq_countP_add_countP (l:=w) (fun i => i==j)
      simpa only [List.countP_eq_length_filter,List.count_eq_length_filter,u] using r
    obtain ⟨t,b⟩ := List.nodup_cons.mp a
    have d : ∀ i∈v, e<u.count i := by
      intro i p
      have z : i≠j := fun x => t (x ▸ p)
      rw [show u.count i=w.count i from List.count_filter (by simp [z])]
      exact h _ (List.mem_cons_of_mem _ p)
    have := ih d b
    have := h _ (by simp : j∈j::v)
    rw [List.length_cons,Nat.succ_mul]
    omega

theorem boundary {qs : Nat → Nat → Nat → Word}
    {dec : Nat → Nat → Nat → List (Option Bool) → Option Nat}
    (p : Fixed C e k qs dec) (a : 2≤n) (b : n<2*C) : e<(qs 0 1 2).count (n+2) := by
  apply Classical.byContradiction
  intro z
  have o : ∀ j, j≠n+2 → bit n j=bit (n+1) j := by
    intro j h
    apply Bool.eq_iff_iff.mpr
    simp [bit]
    omega
  obtain ⟨log,y,r⟩ := HistoryPairRetry.hide o (qs 0 1 2)
  have l : ∀ t, 2≤t → t≤2*C → Screen (bit t) (qs 0 1 2) log ((qs 0 1 2).count (n+2)) →
      dec 0 1 2 log=some t := by
    intro t a b v
    obtain ⟨H,h,u,c,d⟩ := HistoryPairRead.realize a b
    exact (p _ _ _ _ _ _ _ _ h u c (by simp [Visible]) (by simp [Visible]) (by decide)
      d (standard h u d)).2.2 log _ (by omega) v
  have w := (l n a (by omega) y).symm.trans (l (n+1) (by omega) b r)
  simp at w

#print axioms countLength
#print axioms boundary
end HistoryPairRetry
end Envelope
