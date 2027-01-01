import ZeroPad
namespace Envelope
namespace HistoryZero
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin

theorem sums (s : Separate I H E) (o : Over I w) :
    Sum (Path E H) w c n ↔ Sum H w c n := by
  induction w generalizing n with
  | nil => rfl
  | cons i w ih =>
    have b : Over I w := fun _ p => o _ (List.mem_cons_of_mem _ p)
    simp only [Sum,fromOld s (o i (by simp)),ih b]

theorem picks (s : Separate I H E) (o : Over I w) :
    Picks (Path E H) w c ↔ Picks H w c := by
  simp only [Picks,Best,sums s o]

theorem oldMax (s : Separate I H E) (o : Over I w) : maxima (Path E H) w=maxima H w := by
  apply List.filter_congr
  intro y _
  apply Bool.eq_iff_iff.mpr
  simp only [decide_eq_true_eq]
  have h : ∀ i∈w, Reach (Path E H) i y ↔ Reach H i y :=
    fun i p => exists_congr fun _ => fromOld s (o i p)
  exact ⟨fun a i p e t => a i p e ((h i p).mpr t),
    fun a i p e t => a i p e ((h i p).mp t)⟩

theorem sameOld (s : Separate I H E) (r : Separate I G E) (o : Over I w) :
    Same (Path E H) (Path E G) w ↔ Same H G w := by
  have m : ∀ J, Over I (maxima J w) :=
    fun _ _ p => o _ (List.mem_eraseDups.mp (List.mem_filter.mp p).1)
  simp only [Same,oldMax s o,oldMax r o,picks s o,picks r o,picks s (m H),picks r (m G)]

theorem old (h : Bound I H B) (g : Bound I G B) (p : AtMost 0 I H G w) :
    Old I H G w := by
  intro f n o
  have a := Leaves.baseRoom I B
  exact (sameOld (Leaves.sep h a.late) (Leaves.sep g a.late) o).mp
    (p _ a.legal (Leaves.sep h a.late) (Leaves.sep g a.late)
      (fun _ t => False.elim t) f n (fun i t => .inl (o i t)))

#print axioms sums
#print axioms picks
#print axioms oldMax
#print axioms sameOld
#print axioms old
end HistoryZero
end Envelope
