import ScheduleFlags
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {u : Group X S} {ws : List (Feature (X × S))} {gs' : List (Group X S)}

def fields (gs : List (Group X S)) : List (Block X S) :=
  (ones S,[ones X])::gs.map liftGroup

def valid (gs : List (Group X S)) := gs≠[] ∧ ∀ u∈gs, u.2≠[]

theorem readFlags (p : valid gs') (h : covers ws (gs'.flatMap outputs)) :
    covers ws (pack (fields gs')) := by
  have v (b : Group X S) (m : b∈gs') : covers ws (outputs b) :=
    fun _ l => h _ (List.mem_flatMap.mpr ⟨_,m,l⟩)
  intro f m
  obtain ⟨c,n,w⟩ := List.mem_flatMap.mp m
  rcases List.mem_cons.mp n with rfl|e
  · obtain ⟨b,l⟩ := List.exists_mem_of_ne_nil _ p.1
    obtain ⟨_,a⟩ := List.exists_mem_of_ne_nil _ (p.2 _ l)
    have one := (inverseFlags a (v b l)).1
    have r : f=ones (X × S) := by
      simp only [List.map_cons,List.map_nil,List.mem_singleton] at w
      rw [w];funext z;simp [tensor,ones]
    exact r.symm ▸ one
  obtain ⟨b,l,rfl⟩ := List.mem_map.mp e
  obtain ⟨g,n,rfl⟩ := List.mem_map.mp w
  rcases List.mem_cons.mp n with rfl|t
  · obtain ⟨_,a⟩ := List.exists_mem_of_ne_nil _ (p.2 _ l)
    exact (inverseFlags a (v b l)).2.1
  obtain ⟨_,a,rfl⟩ := List.mem_map.mp t
  exact (inverseFlags a (v b l)).2.2

theorem emitFlags (gs : List (Group X S)) : covers (pack (fields gs)) (gs.flatMap outputs) := by
  have z : Span (pack (fields gs)) (ones (X × S)) := by
    rw [show ones (X × S)=tensor (ones S) (ones X) by funext x;simp [tensor,ones]]
    exact .feature (List.mem_flatMap.mpr ⟨(ones S,[ones X]),by simp [fields],by simp⟩)
  intro f m
  obtain ⟨b,l,w⟩ := List.mem_flatMap.mp m
  obtain ⟨t,v,r⟩ := List.mem_flatMap.mp w
  have e (u) (n : u∈localCols b) : Span (pack (fields gs)) (tensor (test b.1) u) :=
    .feature (List.mem_flatMap.mpr ⟨liftGroup b,List.mem_cons_of_mem _
      (List.mem_map_of_mem l),List.mem_map_of_mem n⟩)
  have j := e (ones X) (by simp [localCols])
  have a : Span (pack (fields gs)) (flag b.1 t (some true)) :=
    yes.symm ▸ e (test t) (List.mem_cons_of_mem _ (List.mem_map_of_mem v))
  simp only [List.mem_cons,List.not_mem_nil,or_false] at r
  rcases r with rfl|rfl|rfl
  · have w := subtract z j
    rw [sumOne (a:=b.1) (t:=t)] at w
    simpa only [Rat.add_sub_cancel] using w
  · rw [available (t:=t)] at j
    simpa only [Rat.add_sub_cancel] using subtract j a
  exact a

#print axioms emitFlags
end Schedule
end Shared
