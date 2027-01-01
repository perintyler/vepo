import DeficitLaw
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {Y : Type} {h : Y → X} {u : Feature Y}

variable {ms : List (Feature S)} {r : X × S → Prop} {x : X}

variable {bits : List (S → Bool)} {ts : List (X → Bool)} {groups : List (Group X S)}

namespace Deficit

theorem splitOff (p : Span (fs++gs) f) :
    ∃ u v, Span fs u ∧ Span gs v ∧ ∀ x, f x=u x+v x := by
  induction p with
  | zero => exact ⟨_,_,.zero,.zero,fun _ => by grind⟩
  | feature m =>
    rcases List.mem_append.mp m with n|n
    · exact ⟨_,_,.feature n,.zero,fun _ => by grind⟩
    exact ⟨_,_,.zero,.feature n,fun _ => by grind⟩
  | add _ _ l r =>
    obtain ⟨_,_,a,b,e⟩ := l
    obtain ⟨_,_,c,d,w⟩ := r
    exact ⟨_,_,.add a c,.add b d,fun x => by simp only [e,w];grind⟩
  | scale z _ ih =>
    obtain ⟨_,_,a,b,e⟩ := ih
    exact ⟨_,_,.scale z a,.scale z b,fun x => by simp only [e,Rat.mul_add]⟩

theorem separate (d : ∀ g, Span fs g → Span gs g → g=(fun _ => 0)) :
    rank (fs++gs)=rank fs+rank gs := by
  induction fs with
  | nil => simp [full.mpr (show free ([] : List (Feature X)) from trivial)]
  | cons f fs ih =>
    have t := ih (fun _ w => d _ (more w f))
    rw [List.cons_append]
    by_cases p : Span fs f
    · rw [unchanged.mpr p,unchanged.mpr
        (pass (includeAll (fun _ m => List.mem_append_left gs m)) p),t]
    have n : ¬Span (fs++gs) f := by
      intro m
      obtain ⟨u,v,a,b,e⟩ := splitOff m
      have l : v=(fun x => f x-u x) := by funext x;rw [e];grind
      have z := d v (l.symm ▸ subtract (.feature List.mem_cons_self) (more a f)) b
      have r : f=u := by funext x;rw [e,z,Rat.add_zero]
      exact p (r.symm ▸ a)
    rw [increase n,increase p,t]
    omega

#print axioms separate
end Deficit
end Schedule
end Shared
