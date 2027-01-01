import HorizonCheck
namespace Envelope
namespace HistorySharp
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon
variable {on detour : Bool}

theorem size (p : Prune.Via I E u v) : v.length=u.length := by
  induction p with
  | nil => rfl
  | cons _ _ ih => simp [ih]

theorem rare (p : Prune.Via I E u v)
    (t : ∀ x∈u, ∀ n, Entry I E x i n → x=i) :
    v.count i≤u.count i := by
  induction p with
  | nil => exact Nat.le_refl _
  | @cons x y a u v e _ ih =>
    have r := ih (fun z h => t z (List.mem_cons_of_mem _ h))
    by_cases d : y=i
    · subst y
      rw [t x (by simp) a e]
      simpa using r
    rw [List.count_cons_of_ne d]
    exact Nat.le_trans r (by rw [List.count_cons];omega)

theorem once (l : u.Nodup) (p : i∈u) : u.count i=1 := by
  induction u with
  | nil => simp at p
  | cons x u ih =>
    obtain ⟨n,d⟩ := List.nodup_cons.mp l
    by_cases z : x=i
    · subst x
      simp [List.count_eq_zero_of_not_mem n]
    rw [List.count_cons_of_ne z]
    exact ih d ((List.mem_cons.mp p).resolve_left (Ne.symm z))

theorem single (r : UnitRows I H) (p : Prune.Via I E (maxima (Path E H) u) v)
    (o : I i) (b : i∈maxima (Path E H) u) : v.count i≤1 := by
  classical
  have l : (maxima (Path E H) u).Nodup := List.filter_sublist.nodup (Arms.distinct _)
  apply Nat.le_trans (rare p _) (Nat.le_of_eq (once l b))
  intro x h n e
  apply Classical.byContradiction
  intro z
  exact of_decide_eq_true (List.mem_filter.mp b).2 x
    (List.mem_eraseDups.mp (List.mem_filter.mp h).1) z ⟨_,glue e (r.refl _ o)⟩

#print axioms size
#print axioms rare
#print axioms once
#print axioms single
end HistorySharp
end Envelope
