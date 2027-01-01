import ScheduleNested
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

noncomputable def suffix (us fs : List (Feature X)) := us.drop (us.length-rank fs)

theorem sufficient (p : free us) (n : ∀ b∈cs, rank b.2≤us.length) :
    fits (suffix us) cs := by
  intro b m
  unfold suffix
  have l : free (us.drop (us.length-rank b.2)) :=
    finalFree (fs:=us.take (us.length-rank b.2)) (by rw [List.take_append_drop];exact p)
  rw [full.mpr l,List.length_drop]
  have := n b m
  omega

theorem suffixNested (e : fits (suffix us) cs) : nestedSpans (cs.map (relabel (suffix us))) := by
  intro b l c m h
  obtain ⟨u,v,rfl⟩ := List.mem_map.mp l
  obtain ⟨w,r,rfl⟩ := List.mem_map.mp m
  simp only [relabel,e _ v,e _ r] at h
  change covers (suffix us w.2) (suffix us u.2)
  apply includeAll
  intro f a
  unfold suffix at a ⊢
  apply List.mem_of_mem_drop (i:=us.length-rank u.2-(us.length-rank w.2))
  rwa [List.drop_drop,show us.length-rank w.2+(us.length-rank u.2-(us.length-rank w.2))=
    us.length-rank u.2 by omega]

theorem realize (p : certificate bs cs) :
    ∃ t : List (Feature X) → List (Feature X), fits t cs ∧ rank (pack (cs.map (relabel t)))=total bs := by
  let xs : List (Feature X) := cs.flatMap Prod.snd
  have l : ∀ b∈cs, rank b.2≤(chosen xs).length := by
    intro b m
    exact monotone (fs:=xs) (includeAll (fun _ n => List.mem_flatMap.mpr ⟨_,m,n⟩))
  have h := sufficient (choiceLaw xs).1 l
  exact ⟨_,h,(minimum p h).2 (suffixNested h)⟩

theorem maximal (p : certificate bs cs) {ds : List (Block X S)}
    (w : free (masks ds)) (v : ∀ b∈ds, b∈cs) : total ds≤total bs := by
  obtain ⟨t,e,j⟩ := realize p
  have g : fits t ds := fun _ m => e _ (v _ m)
  rw [← totalMap g,← j]
  apply (tight (bs:=ds.map (relabel t)) (by rw [maskMap];exact w) ?_).1
  intro b m
  obtain ⟨u,n,rfl⟩ := List.mem_map.mp m
  exact List.mem_map_of_mem (v _ n)

#print axioms maximal
end Schedule
end Shared
