import SharpFamily
namespace Envelope
namespace HistorySingle
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistorySharp
variable {on detour : Bool}

theorem comes (p : Prune.Via I E u v) (t : i∈v) :
    ∃ x∈u, ∃ n, Entry I E x i n := by
  induction p with
  | nil => simp at t
  | cons e _ ih =>
    rcases List.mem_cons.mp t with rfl|t
    · exact ⟨_,List.mem_cons_self ..,_,e⟩
    obtain ⟨x,q,h⟩ := ih t
    exact ⟨x,List.mem_cons_of_mem _ q,h⟩

theorem masked (s : Separate I H E)
    (p : Prune.Via I E (maxima (Path E H) u) v) (t : a∈v)
    (r : Reach H a b) (e : a≠b) : b∉maxima (Path E H) u := by
  classical
  intro q
  obtain ⟨x,l,n,d⟩ := comes p t
  obtain ⟨m,h⟩ := r
  have z : x≠b := by
    intro j
    subst x
    cases d with
    | stop _ => exact e rfl
    | step f _ _ => exact (s.2 _ _ _ h).2 f
  exact of_decide_eq_true (List.mem_filter.mp q).2 x
    (List.mem_eraseDups.mp (List.mem_filter.mp l).1) z ⟨_,glue d h⟩

#print axioms comes
#print axioms masked
end HistorySingle
end Envelope
