import FiberCorrelated
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {Y : Type} {h : Y → X} {u : Feature Y}

variable {ms : List (Feature S)} {r : X × S → Prop} {x : X}

variable {bits : List (S → Bool)} {ts : List (X → Bool)} {groups : List (Group X S)}

theorem codeLocal (w : separates r (pack (fields (boards bits (selectors r bits))))) :
    locally r (bits.map test) := by
  intro x a h v s
  have m : pickCode r bits (code r bits x)∈selectors r bits :=
    List.mem_map_of_mem (listedCode _ _ _)
  have p := transferSpan h m
  have u : ∀ z, r z → tensor a (test (pickCode r bits (code r bits x))) z=0 := by
    rintro ⟨y,t⟩ l
    by_cases e : code r bits y=code r bits x
    · have n : pattern bits t∈Multilinear.Cut.cube bits.length :=
        Multilinear.Cut.member.mpr (by simp [pattern])
      have q := List.map_inj_left.mp e _ n
      simp only [decide_eq_decide] at q
      obtain ⟨i,b,g⟩ := q.mp ⟨t,l,rfl⟩
      have j := (samePattern g h).symm.trans (v _ b)
      simp [tensor,j,Rat.zero_mul]
    simp [tensor,test,pickCode,bit,e,Rat.mul_zero]
  have b := w _ (pass (holds (fun _ n => List.mem_cons_of_mem _ n)) p) u (x,s)
  simpa [tensor,test,pickCode,bit,Rat.mul_one] using b

theorem oneFamily (l : bits≠[]) :
    noLoss r bits ↔
    onRows r ((boards bits (selectors r bits)).flatMap outputs)=
      rank ((boards bits (selectors r bits)).flatMap outputs) := by
  by_cases w : Nonempty X
  · obtain ⟨x⟩ := w
    obtain ⟨m,v⟩ := boardLaw l (availableSelectors x r bits)
    refine ⟨fun h => h _ m v,?_⟩
    intro h
    have q := (taggedRows v).mp h
    exact sufficesTagged (codeLocal q) (needAnchor x (codeLocal q) q)
  rw [restrictLaw]
  constructor
  · exact fun _ _ _ _ z => False.elim (w ⟨z.1⟩)
  intro _
  exact (correlated l).mpr ⟨fun x => False.elim (w ⟨x⟩),fun h => False.elim (w h)⟩

#print axioms oneFamily
end Schedule
end Shared
