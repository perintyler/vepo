import LineLaw
namespace Envelope
namespace HistoryLine
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

def Limit (E : Extension) (k : Nat) := ∀ i, E.fresh i → (E.parents i).length≤k

theorem alone (s : Separate I H E) (d : Limit E 0) (f : E.fresh i)
    (q : Path E H x i n) : x=i := by
  cases q with
  | old t => exact ((s.2 _ _ _ t).2 f).elim
  | self _ => rfl
  | step u b _ => simp [List.eq_nil_of_length_eq_zero (Nat.eq_zero_of_le_zero (d _ u))] at b

theorem lost (s : Separate I H E) (d : Limit E 0) (f : E.fresh i)
    (t : i∈w) (m : Mixed w) : ¬Picks (Path E H) w c := by
  rintro ⟨_,_,q⟩
  obtain ⟨n,r⟩ := Copies.common q.1 _ t
  rw [branch s f,List.eq_nil_of_length_eq_zero (Nat.eq_zero_of_le_zero (d i f))] at r
  have e : c=i := by simpa using r.imp_left And.left
  subst c
  obtain ⟨j,p,z⟩ := other (x:=i) m
  obtain ⟨_,u⟩ := Copies.common q.1 _ p
  exact z (alone s d f u)

theorem lostMax (s : Separate I H E) (d : Limit E 0) (f : E.fresh i)
    (t : i∈w) : ¬Picks (Path E H) (maxima (Path E H) w) c := by
  classical
  intro q
  have b : i∈maxima (Path E H) w := by
    apply List.mem_filter.mpr
    refine ⟨List.mem_eraseDups.mpr t,decide_eq_true ?_⟩
    rintro x _ z ⟨_,r⟩
    exact z (alone s d f r)
  exact lost s d f b (mix ((Arms.distinct _).filter _) q.1) q

theorem tooWide (s : Separate I H E) (r : Separate I G E) (d : Limit E 0)
    (fit : Fits k I) (gap : k<width w) (m : Mixed w)
    (o : Over (fun x => I x ∨ E.fresh x) w) (h : Leaves.ReachEq I H G) :
    Same (Path E H) (Path E G) w := by
  have a : ∃ i∈w, E.fresh i := by
    apply Classical.byContradiction
    intro z
    exact Nat.not_le_of_lt gap (overCap fit fun i p => (o i p).resolve_right
      (fun f => z ⟨i,p,f⟩))
  obtain ⟨i,t,f⟩ := a
  refine ⟨?_,fun _ => iff_of_false (lost s d f t m) (lost r d f t m),
    fun _ => iff_of_false (lostMax s d f t) (lostMax r d f t)⟩
  apply List.filter_congr
  intro y hy
  have z := o y (List.mem_eraseDups.mp hy)
  have q : ∀ x, Reach (Path E H) x y ↔ Reach (Path E G) x y :=
    fun _ => ⟨Leaves.pass s (fun x y u v => (h x y u v).mp) z,
      Leaves.pass r (fun x y u v => (h x y u v).mpr) z⟩
  apply Bool.eq_iff_iff.mpr
  simp only [decide_eq_true_eq,q]

#print axioms alone
#print axioms lost
#print axioms lostMax
#print axioms tooWide
end HistoryLine
end Envelope
