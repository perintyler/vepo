import FiberAssembly
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {Y : Type} {h : Y → X} {u : Feature Y}

variable {ms : List (Feature S)} {r : X × S → Prop} {x : X}

variable {bits : List (S → Bool)} {ts : List (X → Bool)} {groups : List (Group X S)}

theorem availableSelectors (x : X) (r : X × S → Prop) (bits : List (S → Bool)) :
    selectors r bits≠[] := by
    intro e
    have m : pickCode r bits (code r bits x)∈selectors r bits :=
      List.mem_map_of_mem (listedCode _ _ _)
    rw [e] at m;cases m

theorem needAnchor (x : X) (p : locally r (bits.map test))
    (w : separates r (pack (fields (boards bits (selectors r bits))))) :
    anchor r (bits.map test) := by
  apply Classical.byContradiction
  intro z
  obtain ⟨f,t,g⟩ := assemble p z (ws:=codes bits) (Multilinear.Cut.distinct _) (fun _ b => b)
  let us := (boards bits (selectors r bits)).map liftGroup
  have j : Span (pack (withTruth us)) (ones (X × S)) := by
    rw [show ones (X × S)=tensor (ones S) (ones X) by funext b;simp [tensor,ones]]
    exact .feature List.mem_cons_self
  have b : Span (pack (withTruth us)) f :=
    pass (holds (fun _ a => List.mem_cons_of_mem _ a)) t
  have eq := w _ (subtract b j) (fun y a => by
    simp only [g y a,listedCode,ite_true,ones,Rat.sub_self])
  apply noOne (p x) (fun e => z ⟨x,e⟩)
  have e : (fun s => f (x,s))=ones S := by
    funext s
    have a : f (x,s)-1=0 := eq (x,s)
    rw [ones];grind
  have d : masks us=bits.map test := by
    simp [masks,us,boards,liftGroup,Function.comp_def]
  rw [← d,← e]
  exact sectionSpan t x

theorem correlated (l : bits≠[]) :
    noLoss r bits ↔ locally r (bits.map test) ∧ (Nonempty X → anchor r (bits.map test)) := by
  constructor
  · intro h
    have p := localTagged l h
    refine ⟨p,?_⟩
    rintro ⟨x⟩
    obtain ⟨m,v⟩ := boardLaw l (availableSelectors x r bits)
    exact needAnchor x p ((taggedRows v).mp (h _ m v))
  rintro ⟨p,q⟩
  by_cases w : Nonempty X
  · exact sufficesTagged p (q w)
  intro gs _ _
  rw [restrictLaw]
  exact fun _ _ _ z => False.elim (w ⟨z.1⟩)

#print axioms correlated
end Schedule
end Shared
