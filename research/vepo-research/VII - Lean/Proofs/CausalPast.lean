import CausalNecessary
namespace Cache
namespace Causal
open Envelope Envelope.HistoryFrontierTags Cache.Residence
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

theorem previous {x : X} (v : Fits src p)
    (h : Plan src p (t++[(.ok x,true)])) :
    Fits src [x] ∧ (x∈p ∨ x∈used t) := by
  induction t generalizing p with
  | nil =>
    cases h with
    | step b _ _ _ =>
      change x∈p at b
      exact ⟨shrink v (by simp) (by simpa),.inl b⟩
  | cons e t ih =>
    cases h with
    | step _ a b d =>
      obtain ⟨s,m⟩ := ih b d
      refine ⟨s,?_⟩
      rcases m with m|m
      · rcases a _ m with z|z
        · exact .inl z
        right
        exact List.mem_filterMap.mpr ⟨e,by simp,by simp [z,Except.toOption]⟩
      exact .inr (later m)

theorem usedMap (f : X → K) (t : List (Event X E)) :
    used (t.map (Cache.encode f))=(used t).map f := by
  induction t with
  | nil => rfl
  | cons e t ih =>
    obtain ⟨r,b⟩ := e
    cases r <;> simp [used,Cache.encode,Except.toOption] at ih ⊢ <;> exact ih

#print axioms previous
#print axioms usedMap
end Causal
end Cache
