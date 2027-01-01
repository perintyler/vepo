import FiberAnchor
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {Y : Type} {h : Y → X} {u : Feature Y}

variable {ms : List (Feature S)} {r : X × S → Prop} {x : X}

variable {bits : List (S → Bool)} {ts : List (X → Bool)} {groups : List (Group X S)}

def boards (bits : List (S → Bool)) (ts : List (X → Bool)) : List (Group X S) :=
  bits.map (fun b => (b,ts))

theorem boardLaw (l : bits≠[]) (n : ts≠[]) :
    (boards bits ts).map Prod.fst=bits ∧ valid (boards bits ts) := by
  refine ⟨by simp [boards,Function.comp_def],⟨by simp [boards,l],?_⟩⟩
  intro g m
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp m
  exact n

theorem transferSpan (p : Span (bits.map test) a) {t : X → Bool} (m : t∈ts) :
    Span (pack ((boards bits ts).map liftGroup)) (tensor a (test t)) := by
  apply shared p
  intro b l
  obtain ⟨k,z,rfl⟩ := List.mem_map.mp l
  have u : liftGroup (k,ts)∈(boards bits ts).map liftGroup :=
    List.mem_map.mpr ⟨_,List.mem_map.mpr ⟨_,z,rfl⟩,rfl⟩
  exact .feature (List.mem_flatMap.mpr ⟨_,u,List.mem_map_of_mem
    (List.mem_cons_of_mem _ (List.mem_map_of_mem m))⟩)

theorem taggedRows (p : valid groups) :
    onRows r (groups.flatMap outputs)=rank (groups.flatMap outputs) ↔
      separates r (pack (fields groups)) := by
  rw [restrictLaw]
  constructor
  · exact fun h f m => h _ (pass (readFlags p (self _)) m)
  exact fun h f m => h _ (pass (emitFlags _) m)

def noLoss (r : X × S → Prop) (bits : List (S → Bool)) :=
  ∀ gs : List (Group X S), gs.map Prod.fst=bits → valid gs →
    onRows r (gs.flatMap outputs)=rank (gs.flatMap outputs)

theorem localTagged (l : bits≠[]) (h : noLoss r bits) : locally r (bits.map test) := by
  intro x
  obtain ⟨m,v⟩ := boardLaw l (show [atom x]≠[] by simp)
  have w := (taggedRows v).mp (h _ m v)
  have e : fields (boards bits [atom x])=withTruth (paint (bits.map test) (atom x)) := by
    simp [fields,withTruth,paint,boards,Function.comp_def,liftGroup,pairTest,localCols]
  rw [e] at w
  apply localNeed
  intro f p
  exact w _ (pass (holds (fun _ n => List.mem_cons_of_mem _ n)) p)

theorem sufficesTagged (p : locally r (bits.map test)) (q : anchor r (bits.map test)) :
    noLoss r bits := by
  rintro gs rfl v
  have e : (gs.map Prod.fst).map test=masks (gs.map liftGroup) := by
    simp [masks,liftGroup,Function.comp_def]
  rw [e] at p q
  exact (taggedRows v).mpr (anchorEnough (baseUnit gs) p q)

#print axioms localTagged
#print axioms sufficesTagged
end Schedule
end Shared
