import ScheduleSpan
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

theorem exchange (h : Span (fs++us) f) (p : ¬Span us f) :
    ∃ gs : List (Feature X), gs.length+1=fs.length ∧ covers (gs++f::us) (fs++us) := by
  induction fs with
  | nil => exact False.elim (p h)
  | cons g fs ih =>
    by_cases m : Span (fs++us) f
    · obtain ⟨gs,l,a⟩ := ih m
      refine ⟨g::gs,by simp [l],?_⟩
      intro t b
      rcases List.mem_cons.mp b with rfl|e
      · exact .feature (by simp)
      exact more (a t e) g
    refine ⟨fs,rfl,?_⟩
    intro t b
    have w : covers (fs++f::us) (f::(fs++us)) := includeAll (by simp;grind)
    rcases List.mem_cons.mp b with rfl|e
    · exact pass w (recover h m)
    exact w t (List.mem_cons_of_mem _ e)

theorem finalFree (a : free (fs++us)) : free us := by
  induction fs with
  | nil => exact a
  | cons _ _ ih => exact ih a.2

theorem subBound (a : free (vs++us)) (p : covers (fs++us) vs) :
    vs.length≤fs.length := by
  generalize b : vs.length=n
  induction n using Nat.strongRecOn generalizing fs vs us with
  | ind n ih =>
   rcases List.eq_nil_or_concat vs with rfl|⟨ts,t,rfl⟩
   · simp at b;omega
   rw [List.concat_eq_append,List.append_assoc,List.singleton_append] at a
   rw [List.concat_eq_append] at p
   obtain ⟨gs,l,h⟩ := exchange (p t (by simp)) (finalFree a).1
   have v := ih ts.length (by rw [List.length_concat] at b;omega) (fs:=gs) (vs:=ts) (us:=t::us) a
     (chain h (fun _ m => p _ (List.mem_append_left _ m)))
     rfl
   rw [List.length_concat] at b
   omega

theorem lower (a : free vs) (p : covers fs vs) : vs.length≤fs.length :=
  subBound (us:=[]) (by simpa) (by simpa)

theorem basis (vs : List (Feature X)) :
    ∃ fs, free fs ∧ covers fs vs ∧ covers vs fs ∧ fs.length≤vs.length := by
  induction vs with
  | nil => exact ⟨[],trivial,self _,self _,Nat.le_refl _⟩
  | cons x vs ih =>
    obtain ⟨fs,v,u,w,l⟩ := ih
    by_cases h : Span fs x
    · refine ⟨fs,v,?_,fun g m => more (w g m) x,by simp;omega⟩
      intro g m
      rcases List.mem_cons.mp m with rfl|p
      · exact h
      exact u _ p
    exact ⟨x::fs,⟨h,v⟩,both (self [x]) u,both (self [x]) w,by simp [l]⟩

#print axioms lower
#print axioms basis
end Schedule
end Shared
