import ScheduleEligible
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

theorem nested (h : covers gs fs) : rank gs=rank fs ↔ covers fs gs := by
  constructor
  · intro e f m
    apply Classical.byContradiction
    intro v
    have l : free (f::chosen fs) := ⟨fun p => v (pass (choiceLaw fs).2.2.1 p),(choiceLaw fs).1⟩
    have c : covers gs (f::chosen fs) := by
      intro g a
      rcases List.mem_cons.mp a with rfl|n
      · exact .feature m
      exact pass h ((choiceLaw fs).2.2.1 _ n)
    have u := monotone c
    rw [full.mpr l,List.length_cons,e] at u
    exact (Nat.not_succ_le_self _) u
  exact same h

theorem holds (h : ∀ b∈bs, b∈cs) : covers (pack cs) (pack bs) := by
  apply includeAll
  intro t m
  obtain ⟨b,n,w⟩ := List.mem_flatMap.mp m
  exact List.mem_flatMap.mpr ⟨_,h _ n,w⟩

theorem perGroup : covers (pack bs) (pack cs) ↔ ∀ b∈cs, given bs b.1 b.2 := by
  constructor
  · exact fun h b l f m => h _ (List.mem_flatMap.mpr ⟨_,l,List.mem_map_of_mem m⟩)
  intro h t m
  obtain ⟨b,n,w⟩ := List.mem_flatMap.mp m
  obtain ⟨f,l,rfl⟩ := List.mem_map.mp w
  exact h _ n _ l

theorem noCost (w : free (masks bs)) :
    rank (pack ((a,fs)::bs))=rank (pack bs) ↔
      (∀ f∈fs, ∀ x, f x=0) ∨ Span (eligible bs fs) a := by
  rw [nested (holds (fun _ m => List.mem_cons_of_mem _ m)),perGroup,← eligibleLaw w]
  constructor
  · exact fun h => h (a,fs) (by simp)
  intro g b m
  rcases List.mem_cons.mp m with rfl|n
  · exact g
  exact perGroup.mp (self (pack bs)) b n

theorem adding (w : free (masks bs)) : rank (pack bs)=total bs := by
  rw [← packRank,← size,full]
  have e : masks (compress bs)=masks bs := by simp [masks,compress,Function.comp_def]
  apply sufficesFree _ (e.symm ▸ w)
  intro b m
  obtain ⟨c,_,rfl⟩ := List.mem_map.mp m
  exact (choiceLaw c.2).1

theorem tight (w : free (masks bs)) (n : ∀ b∈bs, b∈cs)
    : total bs≤rank (pack cs) ∧
      (rank (pack cs)=total bs ↔ ∀ b∈cs,
        (∀ f∈b.2, ∀ x, f x=0) ∨ Span (eligible bs b.2) b.1) := by
  rw [← adding w,nested (holds n),perGroup]
  exact ⟨monotone (holds n),forall_congr' fun _ => forall_congr' fun _ => eligibleLaw w⟩

#print axioms noCost
#print axioms tight
end Schedule
end Shared
