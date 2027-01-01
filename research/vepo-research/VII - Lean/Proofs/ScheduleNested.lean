import ScheduleGreedy
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {Y : Type}

def nestedSpans (cs : List (Block X S)) :=
  ∀ b∈cs, ∀ c∈cs, rank b.2≤rank c.2 → covers c.2 b.2

theorem exactNested (p : certificate bs cs) (v : nestedSpans cs) :
    rank (pack cs)=total bs := by
  apply (tight p.1 p.2.1).2.mpr
  intro b m
  apply Or.inr
  apply pass _ (p.2.2 _ m)
  apply includeAll
  intro a w
  obtain ⟨c,n,rfl⟩ := List.mem_map.mp w
  obtain ⟨l,h⟩ := List.mem_filter.mp n
  exact List.mem_map.mpr ⟨_,List.mem_filter.mpr
    ⟨l,decide_eq_true (v _ m _ (p.2.1 _ l) (of_decide_eq_true h))⟩,rfl⟩

def relabel (t : List (Feature X) → List (Feature Y)) (b : Block X S) : Block Y S :=
  (b.1,t b.2)

variable {t : List (Feature X) → List (Feature Y)}

def fits (t : List (Feature X) → List (Feature Y)) (cs : List (Block X S)) :=
  ∀ b∈cs, rank (t b.2)=rank b.2

theorem maskMap (bs : List (Block X S)) : masks (bs.map (relabel t))=masks bs := by
  simp [masks,relabel,Function.comp_def]

theorem totalMap (e : fits t bs) : total (bs.map (relabel t))=total bs := by
  unfold total
  rw [List.map_map]
  exact congrArg List.sum (List.map_congr_left e)

theorem certMap (p : certificate bs cs) (e : fits t cs) :
    certificate (bs.map (relabel t)) (cs.map (relabel t)) := by
  refine ⟨by rw [maskMap];exact p.1,?_,?_⟩
  · intro c m
    obtain ⟨b,l,rfl⟩ := List.mem_map.mp m
    exact List.mem_map_of_mem (p.2.1 b l)
  intro b m
  obtain ⟨c,l,rfl⟩ := List.mem_map.mp m
  change Span (heavy _ (rank (t c.2))) c.1
  rw [e _ l]
  apply pass _ (p.2.2 c l)
  apply includeAll
  intro a q
  obtain ⟨d,n,rfl⟩ := List.mem_map.mp q
  obtain ⟨r,h⟩ := List.mem_filter.mp n
  exact List.mem_map.mpr ⟨relabel t d,List.mem_filter.mpr
    ⟨List.mem_map_of_mem r,by simpa only [relabel,e _ (p.2.1 d r)] using h⟩,rfl⟩

theorem minimum (p : certificate bs cs) (e : fits t cs) :
    total bs≤rank (pack (cs.map (relabel t))) ∧
    (nestedSpans (cs.map (relabel t)) → rank (pack (cs.map (relabel t)))=total bs) := by
  have v := certMap p e
  have r : fits t bs := fun _ m => e _ (p.2.1 _ m)
  rw [← totalMap r]
  exact ⟨(tight v.1 v.2.1).1,exactNested v⟩

#print axioms minimum
end Schedule
end Shared
