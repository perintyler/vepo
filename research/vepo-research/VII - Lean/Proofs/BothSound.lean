import BothEntry
namespace Envelope
namespace HistoryBoth
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

variable {f : Nat → Nat}

theorem equalPicks (s : Separate I H E) (r : Separate I G E) (k : Prune.Narrow E 1)
    (h : 2≤w.length → Winners I H G w) :
    ∀ i, Picks (Path E H) (w.map f) i ↔ Picks (Path E G) (w.map f) i := by
  intro i
  by_cases l : 2≤w.length
  · exact ⟨forward k s r (h l),forward k r s (fun _ o j => (h l _ o j).symm)⟩
  simp [Picks,l]

theorem sound (m : Mixed w) (h : IDKey I H G w) : SeenOne I H G w := by
  intro E _ s r k f t o
  have eq : maxima (Path E H) (w.map f) = maxima (Path E G) (w.map f) := by
    apply List.filter_congr
    intro y hy
    have z := o y (List.mem_eraseDups.mp hy)
    have q : ∀ x, Reach (Path E H) x y ↔ Reach (Path E G) x y :=
      fun _ => ⟨Leaves.pass s (fun x y u v => (h.1 x y u v).mp) z,
        Leaves.pass r (fun x y u v => (h.1 x y u v).mpr) z⟩
    apply Bool.eq_iff_iff.mpr
    simp only [decide_eq_true_eq,q]
  refine ⟨eq,equalPicks s r k (fun _ => h.2 _ (.inl rfl) m),?_⟩
  rw [eq,maxima,ordered t,List.filter_map]
  apply equalPicks s r k
  exact fun l => h.2 _ (.inr ⟨_,rfl⟩) (mix (List.filter_sublist.nodup (Arms.distinct w)) l)

theorem reach (h : Bound I H B) (g : Bound I G B) (m : Mixed w)
    (s : SeenOne I H G w) : Leaves.ReachEq I H G := by
  obtain ⟨x,u,y,v,z⟩ := m
  intro a b p q
  have t := (s (fan w B a) (fanLegal p) (fanSep h) (fanSep g) (fun _ _ => by simp [fan]) (mark B y b) ?_ ?_).1
  · have r := marked h p q u v z
    rw [t,marked g p q u v z] at r
    exact ⟨fun t => Classical.byContradiction fun b => r.mp b t,
      fun t => Classical.byContradiction fun b => r.mpr b t⟩
  · have := h.visible b q
    intro i _ j _ e
    unfold mark at e
    split at e <;> split at e <;> omega
  intro i hi
  obtain ⟨j,jw,rfl⟩ := List.mem_map.mp hi
  unfold mark
  split
  · exact .inl q
  exact .inr ⟨j,jw,rfl⟩

#print axioms equalPicks
#print axioms sound
#print axioms reach
end HistoryBoth
end Envelope
