import HallSupply
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

def short (is : List I) (R : I → X → Prop) (need : I → Int) (xs : List X) (s : I → Prop) :=
  supply is R s xs<mass is s need

theorem step (h : ok is R need (x::xs)) (s : I → Prop) :
    mass is s need≤bit (touches is R s x)+supply is R s xs := h s

theorem gap (h : ok is R need (x::xs)) (s : I → Prop) :
    mass is s need≤1+supply is R s xs := by
  have := step h s
  unfold bit at this
  split at this <;> omega

theorem meet (h : ok is R need (x::xs))
    (a : short is R need xs s) (b : short is R need xs t) :
    short is R need xs (both s t) := by
  have := modular is s t need
  have := submodular is R s t xs
  have := gap h (either s t)
  unfold short at *
  omega

theorem core (h : ok is R need (x::xs)) (a : short is R need xs s) (js : List I) :
    ∃ t, short is R need xs t ∧ ∀ i∈js, t i → ∀ u, short is R need xs u → u i := by
  induction js with
  | nil => exact ⟨s,a,by simp⟩
  | cons j js ih =>
    obtain ⟨t,b,f⟩ := ih
    by_cases k : ∃ u, short is R need xs u ∧ ¬u j
    · obtain ⟨u,c,w⟩ := k
      refine ⟨_,meet h b c,?_⟩
      intro i m r
      rcases List.mem_cons.mp m with rfl|m
      · exact False.elim (w r.2)
      exact f i m r.1
    refine ⟨t,b,?_⟩
    intro i m r
    rcases List.mem_cons.mp m with rfl|m
    · exact fun u c => Classical.byContradiction (fun w => k ⟨u,c,w⟩)
    exact f i m r

theorem pivot (h : ok is R need (x::xs)) (a : ¬ok is R need xs) :
    ∃ i∈is, R i x ∧ ∀ u, short is R need xs u → u i := by
  have b : ∃ s, short is R need xs s :=
    Classical.byContradiction (fun z => a (fun s => Int.le_of_not_gt (fun w => z ⟨s,w⟩)))
  obtain ⟨s,c⟩ := b
  obtain ⟨t,d,f⟩ := core h c is
  have k := step h t
  unfold bit at k
  split at k
  · rename_i e
    obtain ⟨i,m,r,p⟩ := e
    exact ⟨i,m,p,f i m r⟩
  unfold short at d
  omega

#print axioms pivot
end Hall
end Occupancy
