import MutualRaw
namespace Envelope
namespace HistoryMutual
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp
variable {on detour : Bool}

theorem enter (p : Prune.Via I E u v) (o : Over I v) (m : x∈u) :
    ∃ i n, I i ∧ Entry I E x i n := by
  induction p with
  | nil => simp at m
  | cons a _ ih =>
    rcases List.mem_cons.mp m with rfl|m
    · exact ⟨_,_,o _ (by simp),a⟩
    exact ih (fun _ h => o _ (List.mem_cons_of_mem _ h)) m

theorem topFresh (h : ∀ x y, I x → I y → Reach H x y) (o : Over (Leaves.Vis I E) u)
    (p : Prune.Via I E (maxima (Path E H) u) v) (q : Over I v) (l : 2≤v.length) :
    Over E.fresh (maxima (Path E H) u) := by
  classical
  have m := mix (List.filter_sublist.nodup (Arms.distinct _)) (size p ▸ l :
    2≤(maxima (Path E H) u).length)
  intro i b
  refine (o i (List.mem_eraseDups.mp (List.mem_filter.mp b).1)).resolve_left ?_
  intro z
  obtain ⟨x,t,e⟩ := HistoryReplay.other (x:=i) m
  obtain ⟨j,_,a,r⟩ := enter p q t
  obtain ⟨_,s⟩ := h _ _ a z
  exact of_decide_eq_true (List.mem_filter.mp b).2 x
    (List.mem_eraseDups.mp (List.mem_filter.mp t).1) e ⟨_,glue r s⟩

theorem ceiling {F : Nat → Nat} (a : Named u F) (f : Fits d E.fresh)
    (h : ∀ x y, I x → I y → Reach H x y) (o : Over (Leaves.Vis I E) (u.map F))
    (p : Prune.Via I E (maxima (Path E H) (u.map F)) v) (q : Over I v) (l : 2≤v.length) :
    v.length≤min d (width u) := by
  have t := overCap f (topFresh h o p q l)
  rw [nodupWidth (w:=maxima (Path E H) (u.map F)) (List.filter_sublist.nodup (Arms.distinct _))] at t
  rw [size p]
  refine Nat.le_min.mpr ⟨t,?_⟩
  rw [← widthOf a]
  exact List.filter_sublist.length_le

#print axioms enter
#print axioms topFresh
#print axioms ceiling
end HistoryMutual
end Envelope
