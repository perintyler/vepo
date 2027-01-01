import ScheduleCore
namespace Envelope
namespace HistorySchedule
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay

variable {ids : Word} {F D : Nat → Nat}

theorem railRows (l : n≤2*k+1) (a₀ : ∀ i∈ids, i<B ∨ B+2*k<i) :
    Ready ids (rows (wire w v B k a F D) (List.range' B n)) := by
  induction n with
  | zero => trivial
  | succ n ih =>
    rw [List.range'_concat,Nat.one_mul]
    apply append (ih (by omega))
    have s : B+n≤B+2*k := by omega
    refine ⟨?_,?_,by trivial⟩
    · intro p
      rcases List.mem_append.mp p with q|q
      · have := a₀ _ q
        omega
      have := List.mem_range'_1.mp q
      omega
    intro i p
    apply List.mem_append.mpr
    right
    apply List.mem_range'_1.mpr
    simp only [wire,rails,ite_eq_left s] at p
    split at p
    · simp at p
    obtain rfl := List.mem_singleton.mp p
    split <;> omega

theorem spareDistinct (w v : Word) (B k : Nat) : (spare w v B k).Nodup :=
  namedMap (HistoryShape.distinct _ _ _) (List.filter_sublist.nodup (Arms.distinct _))

theorem first (h : ∀ i∈ids, i<B) :
    Ready ids (rows (wire w v B k a F D) (spare w v B k ++ List.range' B (2*k+1))) := by
  apply append
  · apply batch (spareDistinct ..)
    intro i p
    have e := (spareFresh (a:=a) (F:=F) (D:=D) p).2
    refine ⟨fun t => low (by have := h _ t;omega) p,?_⟩
    rw [e]
    exact List.nil_subset _
  apply railRows (Nat.le_refl _)
  intro i p
  rcases List.mem_append.mp p with t|t
  · exact .inl (h _ t)
  exact .inr (Nat.lt_of_not_ge fun l => low l t)

#print axioms railRows
#print axioms spareDistinct
#print axioms first
end HistorySchedule
end Envelope
