import CausalPanel
namespace Cache
namespace Preview
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n d : Nat} {k : K} {q : List (Event X E)}

def Need (k : K) : List (Event K E) → Prop
  | [] => False
  | (.error _,_)::r => Need k r
  | (.ok x,b)::r => (x=k ∧ b=true) ∨ (x≠k ∧ Need k r)

variable {r : List (Event K E)} {e : Event K E}

theorem before (h : Need k r) : Need k (e::r) ∨ e.1=.ok k := by
  obtain ⟨a,b⟩ := e
  cases a with
  | error => exact .inl h
  | ok x =>
    by_cases p : x=k
    · exact .inr (congrArg _ p)
    exact .inl (.inr ⟨p,h⟩)

theorem needed {l : List K} (h : Need k r) (a : Plan dst l r) : k∈l := by
  induction a with
  | stop => cases h
  | @step p s e t v w _ _ ih =>
    obtain ⟨x,b⟩ := e
    cases x with
    | error =>
      rcases w k (ih h) with u|u
      · exact u
      cases u
    | ok x =>
      rw [Need] at h
      rcases h with ⟨rfl,rfl⟩|⟨z,h⟩
      · exact v
      rcases w _ (ih h) with u|u
      · exact u
      exact False.elim (z (Except.ok.inj u))

theorem occurs (h : Need k r) : k∈used r := by
  induction r with
  | nil => cases h
  | cons e r ih =>
    obtain ⟨x,b⟩ := e
    cases x with
    | error => exact later (ih h)
    | ok x =>
      rw [Need] at h
      rcases h with ⟨rfl,rfl⟩|⟨_,h⟩
      · simp [used,Except.toOption]
      exact later (ih h)

open Classical in
noncomputable def pending (r : List (Event K E)) :=
  pack id ((used r).filter (fun k => decide (Need k r)))

theorem pendingMem : k∈pending r ↔ Need k r := by
  simp [pending,Cache.mem]
  exact fun h => occurs h

#print axioms before
#print axioms needed
#print axioms occurs
#print axioms pendingMem
end Preview
end Cache
