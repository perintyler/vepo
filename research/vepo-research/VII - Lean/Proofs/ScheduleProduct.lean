import ScheduleUnital
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

noncomputable def compress (bs : List (Block X S)) : List (Block X S) :=
  bs.map (fun b => (b.1,chosen b.2))

noncomputable def total (bs : List (Block X S)) := (bs.map (fun b => rank b.2)).sum

theorem size (bs : List (Block X S)) : (pack (compress bs)).length=total bs := by
  induction bs with
  | nil => rfl
  | cons b bs ih =>
    obtain ⟨a,fs⟩ := b
    change ((chosen fs).map (tensor a) ++ pack (compress bs)).length=rank fs+total bs
    rw [List.length_append,List.length_map,ih];rfl

theorem equalSpan (bs : List (Block X S)) :
    covers (pack (compress bs)) (pack bs) ∧ covers (pack bs) (pack (compress bs)) := by
  induction bs with
  | nil => exact ⟨self _,self _⟩
  | cons b bs ih =>
    obtain ⟨a,fs⟩ := b
    obtain ⟨_,u,w,_⟩ := choiceLaw fs
    exact ⟨both (liftSpan a u) ih.1,both (liftSpan a w) ih.2⟩

theorem packRank (bs : List (Block X S)) : rank (pack (compress bs))=rank (pack bs) :=
  same (equalSpan bs).1 (equalSpan bs).2

theorem ceiling (bs : List (Block X S)) : rank (pack bs)≤total bs := by
  rw [← packRank,← size]
  exact (choiceLaw _).2.2.2

theorem exactRank [Nonempty X] (u : unital bs) :
    rank (pack bs)=total bs ↔ free (masks bs) := by
  have e : masks bs=masks (compress bs) := by simp [masks,compress,Function.comp_def]
  rw [← packRank,← size,full,e]
  constructor
  · apply fun h => necessity h ?_
    intro b m
    obtain ⟨c,n,rfl⟩ := List.mem_map.mp m
    exact pass (choiceLaw c.2).2.1 (u _ n)
  apply sufficesFree
  intro b m
  obtain ⟨c,_,rfl⟩ := List.mem_map.mp m
  exact (choiceLaw c.2).1

#print axioms ceiling
#print axioms exactRank
end Schedule
end Shared
