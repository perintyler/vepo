import MaskTaggedLaw
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {ms : List (Feature S)}

variable {groups : List (Group X S)} {g' : Group X S} {bits ls rs : List (S → Bool)}

theorem allEligible (h : ¬Nonempty X) :
    eligible (fields groups) fs=ones S::(groups.map Prod.fst).map test := by
  have w (us : List (Feature X)) : covers us fs := by
    intro f _
    rw [show f=(fun _ => 0) by funext x;exact False.elim (h ⟨x⟩)]
    exact .zero
  have r : (fields groups).filter (fun b => decide (covers b.2 fs))=fields groups := by
    exact List.filter_eq_self.mpr (fun b _ => decide_eq_true (w _))
  rw [eligible,r]
  simp [masks,fields,Function.comp_def,liftGroup]

theorem vacuous (h : ¬Nonempty X) (v : valid groups) (m : g'.2≠[]) :
    rank ((g'::groups).flatMap outputs)=rank (groups.flatMap outputs) := by
  apply (increment v m).mpr
  intro f _
  rw [show tensor (test g'.1) f=(fun _ => 0) by funext z;exact False.elim (h ⟨z.1⟩)]
  exact .zero

theorem emptyBoundary (h : ¬Nonempty X) :
    precise X bits ↔ bits=[] ∨ ∀ b : S → Bool, Span (ones S::bits.map test) (test b) := by
  constructor
  · intro p
    by_cases l : bits=[]
    · exact Or.inl l
    right
    intro b
    let gs : List (Group X S) := bits.map fun a => (a,[fun _ => true])
    have n : gs.map Prod.fst=bits := by simp [gs,Function.comp_def]
    have v : valid gs := by
      refine ⟨by simp [gs,l],?_⟩
      intro g m
      obtain ⟨_,_,rfl⟩ := List.mem_map.mp m
      simp
    have e := p _ n v (b,[fun _ => true]) (by simp)
    rw [allEligible h,n] at e
    exact e.mp (vacuous h v (by simp))
  rintro (l|w) gs rfl v g m
  · exact False.elim (v.1 (List.map_eq_nil_iff.mp l))
  rw [allEligible h]
  exact ⟨fun _ => w _,fun _ => vacuous h v m⟩

#print axioms emptyBoundary
end Schedule
end Shared
