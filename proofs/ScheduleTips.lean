import ScheduleRails
namespace Envelope
namespace HistorySchedule
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay

variable {ids : Word} {F D : Nat → Nat}

theorem last (h : ∀ i∈ids, i<B) (e : v.map F⊆ids) :
    Ready (ids++(spare w v B k ++ List.range' B (2*k+1)))
      (rows (wire w v B k a F D) (v.eraseDups.map (tip B k))) := by
  apply batch (namedMap (HistoryShape.distinct _ _ _) (Arms.distinct _))
  intro i p
  obtain ⟨x,b,rfl⟩ := List.mem_map.mp p
  have q := List.mem_eraseDups.mp b
  constructor
  · intro t
    rcases List.mem_append.mp t with u|r
    · have := h _ u
      unfold tip at this
      omega
    rcases List.mem_append.mp r with u|u
    · exact HistoryShape.kept q u
    have := List.mem_range'_1.mp u
    unfold tip at this
    omega
  rw [connect,ite_eq_left q]
  intro j t
  apply List.mem_append.mpr
  rcases List.mem_cons.mp t with rfl|r
  · exact .inl (e (List.mem_map_of_mem q))
  right
  apply List.mem_append.mpr
  rcases List.mem_cons.mp r with rfl|r
  · have z := railRange (B:=B) (b':=decide (x=a)) (Nat.min_le_left k (D x))
    exact .inr (List.mem_range'_1.mpr (by omega))
  left
  split at r
  · exact r
  simp at r

theorem schedule (h : ∀ i∈ids, i<B) (e : v.map F⊆ids) :
    Ready ids (rows (wire w v B k a F D)
      (spare w v B k ++ List.range' B (2*k+1) ++ v.eraseDups.map (tip B k))) :=
  append (first h) (last h e)

theorem ready (h : Valid S v o) : Ready v.eraseDups (appends o v) := by
  have l : ∀ i∈v.eraseDups, i<startAt o v :=
    fun i p => (HistoryReplay.bound o v true).visible i (List.mem_eraseDups.mp p)
  have e : o.selected.map o.rename⊆v.eraseDups := by
    rw [h.2.2];exact fun _ p => List.mem_eraseDups.mpr p
  exact schedule l e

#print axioms last
#print axioms schedule
#print axioms ready
end HistorySchedule
end Envelope
