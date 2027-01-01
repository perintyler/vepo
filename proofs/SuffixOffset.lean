import SuffixProbe
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

theorem value (u t : Word) :
    (dist u t : Int) = (u.length : Int)+t.length-2*score u t := by
  obtain ⟨z,⟨a,b⟩,e⟩ := achieve u t
  have := a.length_le
  have := b.length_le
  unfold dist
  omega

theorem revealLength (u t : Word) : dist (t++u) t=u.length := by
  have e : score (t++u) t=t.length := (exact ..).mpr (List.sublist_append_left ..)
  rw [dist,e,List.length_append]
  omega

theorem offset (d : Int) :
    (∀ p, (dist (p++u) t : Int)-dist (p++v) t=d) ↔
      table t u=table t v ∧ (u.length : Int)-v.length=d := by
  constructor
  · intro h
    have a := h t
    rw [revealLength,revealLength] at a
    refine ⟨complete.mpr ?_,a⟩
    intro p
    specialize h p
    rw [value,value,List.length_append,List.length_append] at h
    omega
  rintro ⟨e,l⟩ p
  rw [value,value,complete.mp e p,List.length_append,List.length_append]
  omega

theorem distance :
    (∀ p, dist (p++u) t=dist (p++v) t) ↔
      table t u=table t v ∧ u.length=v.length := by
  simpa only [Int.sub_eq_zero,Int.ofNat_inj] using (offset (u:=u) (v:=v) (t:=t) 0)

theorem shortTestFails : score [none] [none,some 0]=score [some 0] [none,some 0] ∧
    table [none,some 0] [none]≠table [none,some 0] [some 0] := by decide

theorem lengthMatters : table [none] [none]=table [none] [none,none] ∧
    dist [none] [none]≠dist [none,none] [none] := by decide

#print axioms distance
#print axioms offset
end Residual
end Alignment
end CutModel
