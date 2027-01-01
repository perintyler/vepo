import JoinLaw
namespace Envelope
namespace HistoryZero
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin

def Off (I : Nat → Prop) (H G : Row) :=
  ∀ x y, I x → I y → x≠y → (Reach H x y ↔ Reach G x y)

def Old (I : Nat → Prop) (H G : Row) (w : Word) :=
  ∀ f, Named w f → Over I (w.map f) → Same H G (w.map f)

theorem only (d : Prune.Narrow E 0) (e : x≠y)
    (p : Reach (Path E H) x y) : Reach H x y := by
  obtain ⟨_,t⟩ := p
  cases t with
  | old t => exact ⟨_,t⟩
  | self _ => exact (e rfl).elim
  | step f u _ => simp [List.eq_nil_of_length_eq_zero (Nat.eq_zero_of_le_zero (d _ f))] at u

theorem pass (s : Separate I H E) (d : Prune.Narrow E 0)
    (o : Over (Leaves.Vis I E) w) (h : Off I H G)
    (u : y∈w) (e : x≠y) (p : Reach (Path E H) x y) :
    Reach (Path E G) x y := by
  obtain ⟨_,r⟩ := only d e p
  obtain ⟨a,b⟩ := s.2 _ _ _ r
  obtain ⟨_,v⟩ := (h _ _ a ((o _ u).resolve_right b) e).mp ⟨_,r⟩
  exact ⟨_,.old v⟩

theorem top (s : Separate I H E) (r : Separate I G E) (d : Prune.Narrow E 0)
    (o : Over (Leaves.Vis I E) w) (h : Off I H G) :
    maxima (Path E H) w=maxima (Path E G) w := by
  apply List.filter_congr
  intro y p
  have u := List.mem_eraseDups.mp p
  apply Bool.eq_iff_iff.mpr
  simp only [decide_eq_true_eq]
  have q : Off I G H := fun i j a b z => (h i j a b z).symm
  exact ⟨fun a x t e p => a x t e (pass r d o q u e p),
    fun a x t e p => a x t e (pass s d o h u e p)⟩

theorem isolated (s : Separate I H E) (r : Separate I G E) (d : Prune.Narrow E 0)
    (o : Over (Leaves.Vis I E) w) (h : Off I H G) (m : Mixed w)
    (t : i∈w) (f : E.fresh i) : Same (Path E H) (Path E G) w :=
  ⟨top s r d o h,fun _ => iff_of_false (HistoryLine.lost s d f t m) (HistoryLine.lost r d f t m),
    fun _ => iff_of_false (HistoryLine.lostMax s d f t) (HistoryLine.lostMax r d f t)⟩

#print axioms only
#print axioms pass
#print axioms top
#print axioms isolated
end HistoryZero
end Envelope
