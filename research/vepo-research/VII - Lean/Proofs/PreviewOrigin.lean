import PreviewNeed
namespace Cache
namespace Preview
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n d : Nat} {k : K} {q : List (Event X E)}

theorem origin (v : Fits src p) (a : Plan src p (q++t)) :
    ∃ l, Fits src l ∧ Plan src l t ∧ ∀ x∈l, x∈p ∨ x∈used q := by
  induction q generalizing p with
  | nil => exact ⟨p,v,a,fun _ h => .inl h⟩
  | cons e q ih =>
    cases a with
    | step _ u b r =>
      obtain ⟨l,f,w,o⟩ := ih b r
      refine ⟨l,f,w,?_⟩
      intro x m
      rcases o _ m with h|h
      · rcases u x h with z|z
        · exact .inl z
        exact .inr (List.mem_filterMap.mpr ⟨e,by simp,by simp [z,Except.toOption]⟩)
      exact .inr (later h)

theorem preimage (a : Plan src p t) (h : Need k (t.map (Cache.encode f))) :
    ∃ x∈p, f x=k := by
  induction a with
  | stop => cases h
  | @step p s e t v w _ _ ih =>
    obtain ⟨x,b⟩ := e
    cases x with
    | error =>
      obtain ⟨y,m,g⟩ := ih h
      rcases w _ m with u|u
      · exact ⟨_,u,g⟩
      cases u
    | ok x =>
      rw [List.map_cons,Cache.encode,Need] at h
      rcases h with ⟨z,rfl⟩|⟨z,h⟩
      · exact ⟨x,v,z⟩
      obtain ⟨y,m,g⟩ := ih h
      rcases w _ m with u|u
      · exact ⟨_,u,g⟩
      exact False.elim (z ((congrArg f (Except.ok.inj u)).trans g))

theorem seen (a : Plan src [] (q++t)) (h : Need k (t.map (Cache.encode f))) :
    k∈used (q.map (Cache.encode f)) ∧ Eligible src f k := by
  obtain ⟨l,v,r,u⟩ := origin (by simp [Fits]) a
  obtain ⟨x,m,g⟩ := preimage r h
  rw [usedMap]
  exact ⟨List.mem_map.mpr ⟨x,by simpa using u x m,g⟩,
    x,g,shrink v (by simp) (by simpa)⟩

#print axioms origin
#print axioms preimage
#print axioms seen
end Preview
end Cache
