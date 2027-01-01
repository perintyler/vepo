import CausalRetain
namespace Cache
namespace Causal
open Envelope Envelope.HistoryFrontierTags Cache.Residence
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

theorem representatives {ks : List K} (h : ∀ k∈ks, Eligible src f k) :
    ∃ l, List.map f l=ks ∧ ∀ x∈l, Fits src [x] := by
  induction ks with
  | nil => exact ⟨[],rfl,by simp⟩
  | cons k ks ih =>
    obtain ⟨x,v,b⟩ := h k (by simp)
    obtain ⟨l,rfl,q⟩ := ih (fun z w => h z (by simp [w]))
    refine ⟨x::l,by simp [v],?_⟩
    intro y m
    rcases List.mem_cons.mp m with rfl|m
    · exact b
    exact q _ m

theorem necessary {n : Nat} (h : Online n E src dst f) : Room n src dst f := by
  obtain ⟨u,a⟩ := h
  intro ks d b g
  obtain ⟨l,rfl,v⟩ := representatives g
  rw [List.length_map] at b
  apply shrink (Causal.fit a b) d
  intro y m
  obtain ⟨x,s,rfl⟩ := List.mem_map.mp m
  exact resident a b s (v _ s)

#print axioms representatives
#print axioms necessary
end Causal
end Cache
