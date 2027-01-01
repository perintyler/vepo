import ScheduleRepeat
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {ms : List (Feature S)}

def clearMasks (ms : List (Feature S)) := free (ms.filter fun u => decide (u≠fun _ => 0))

noncomputable def trim (bs : List (Block X S)) :=
  bs.filter fun b => decide (b.1≠fun _ => 0)

theorem trimFree (w : clearMasks (masks bs)) : free (masks (trim bs)) := by
  simpa only [clearMasks,masks,List.filter_map,Function.comp_def,trim] using w

theorem trimCovers (bs : List (Block X S)) : covers (pack (trim bs)) (pack bs) := by
  apply perGroup.mpr
  intro b m f n
  by_cases h : b.1=(fun _ => 0)
  · rw [h,show tensor (fun _ : S => 0) f=(fun _ => 0) by funext t;simp [tensor,Rat.zero_mul]]
    exact .zero
  exact .feature (List.mem_flatMap.mpr ⟨b,List.mem_filter.mpr ⟨m,decide_eq_true h⟩,
    List.mem_map_of_mem n⟩)

theorem reuseCriterion (w : clearMasks (masks bs)) :
    given bs a fs ↔ (∀ f∈fs, ∀ x, f x=0) ∨ Span (eligible bs fs) a := by
  constructor
  · intro h
    have p : given (trim bs) a fs := fun _ n => pass (trimCovers bs) (h _ n)
    rcases (eligibleLaw (trimFree w)).mp p with l|r
    · exact Or.inl l
    apply Or.inr
    apply pass _ r
    apply includeAll
    intro t m
    obtain ⟨c,n,rfl⟩ := List.mem_map.mp m
    obtain ⟨v,q⟩ := List.mem_filter.mp n
    exact List.mem_map.mpr ⟨c,List.mem_filter.mpr ⟨(List.mem_filter.mp v).1,q⟩,rfl⟩
  rintro (u|p)
  · intro f m
    rw [show tensor a f=(fun _ => 0) by funext z;simp [tensor,u f m,Rat.mul_zero]]
    exact .zero
  exact includeEligible p

theorem conflict (h : ¬ clearMasks ms) : ∃ as' b cs, ms=as'++b::cs ∧ b≠(fun _ => 0) ∧ Span cs b := by
  induction ms with
  | nil => exact False.elim (h trivial)
  | cons b ms ih =>
    by_cases u : clearMasks ms
    · by_cases z : b=(fun _ => 0)
      · exact False.elim (h (by simpa [clearMasks,z] using u))
      refine ⟨[],b,ms,rfl,z,?_⟩
      have p : Span (ms.filter fun v => decide (v≠fun _ => 0)) b := by
        apply Classical.byContradiction
        intro w
        apply h
        simp only [clearMasks,List.filter_cons,decide_eq_true z,ite_true]
        exact ⟨w,u⟩
      exact pass (includeAll (fun _ m => (List.mem_filter.mp m).1)) p
    obtain ⟨xs,c,ys,e,v,r⟩ := ih u
    exact ⟨b::xs,c,ys,by rw [e];rfl,v,r⟩

#print axioms conflict
#print axioms reuseCriterion
end Schedule
end Shared
