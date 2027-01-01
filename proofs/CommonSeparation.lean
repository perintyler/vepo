import CommonDecoder
namespace Envelope
namespace CommonList
open Histogram Occupancy.Batch
variable {Q R X : Type} {F G : Nat → X} {m i j : Nat}

def mark (i : Nat) := if i=1 then 1 else 0

theorem different (h : 2≤m) : Varies m mark :=
  ⟨1,⟨by decide,by omega⟩,2,⟨by decide,h⟩,by decide⟩

theorem cheap (h : 2≤m) : cost (outputs m mark)=2 := by
  have d : (Classes.others (PrivateQuery.labels m) mark 0).Nodup :=
    List.Nodup.sublist List.filter_sublist List.nodup_range'
  have b : Classes.others (PrivateQuery.labels m) mark 0 ⊆ [1] := by
    intro i l
    have := (Classes.outsider.mp l).2
    simp [mark] at this
    simp [this]
  have a := d.length_le_of_subset b
  have u : cost (outputs m mark) ≤ 2 := by
    rw [← Histogram.optimum,Classes.optimum]
    refine .inl ⟨0,?_⟩
    rw [List.length_cons,List.length_nil] at a
    unfold FixedLoss.need
    split <;> omega
  obtain ⟨qs,p,l⟩ := (Histogram.optimum m (cost (outputs m mark)) mark).mpr (Nat.le_refl _)
  obtain ⟨i,r,j,s,t⟩ := different h
  have y := Nat.le_trans ((Classes.distance _ _).mp p i r j s t) (FixedLoss.size _ _ _)
  omega

theorem separation (m k : Nat) (h : 2≤m) :
    (∀ G, Forecast m mark G → cost (outputs m G)=2) ∧
    ((∃ qs, Works m (Target.observe m) (Forecast m mark) qs ∧ qs.length≤k) ↔
      (2*m+2)/3 ≤ k) := by
  refine ⟨fun _ t => (samePrice t).symm.trans (cheap h),?_⟩
  rw [allDraws (different h),Guaranteed.cost,ite_eq_right (by omega)]

#print axioms separation
end CommonList
end Envelope
