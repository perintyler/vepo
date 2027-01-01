import ResidenceWitness
namespace Cache
namespace Residence
open Envelope Envelope.HistoryFrontierTags
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

def used (t : List (Event X E)) := t.filterMap (fun e => e.1.toOption)

open Classical in
noncomputable def trim (p : List X) (t : List (Event X E)) :=
  p.filter (fun x => decide (x∈used t))

theorem included {x : X} : x∈trim p t ↔ x∈p ∧ x∈used t := by
  simp [trim]

theorem trimmed (h : Fits src p) (t : List (Event X E)) : Fits src (trim p t) :=
  shrink h (h.1.filter _) (fun _ m => (included.mp m).1)

theorem length (h : Fits src p) (t : List (Event X E)) :
    (trim p t).length≤t.length := by
  have a : trim p t⊆used t := fun _ m => (included.mp m).2
  exact Nat.le_trans ((trimmed h _).1.length_le_of_subset a) (List.length_filterMap_le ..)

theorem grow {q : List X} {e : Event X E} (a : Allowed p e q) (h : Fits src q) :
    q.length≤p.length+1 := by
  obtain ⟨r,b⟩ := e
  cases r with
  | error d =>
    have s : q⊆p := by
      intro x j
      rcases a _ j with u|u
      · exact u
      cases u
    have := h.1.length_le_of_subset s
    omega
  | ok v =>
    have s : q⊆v::p := by
      intro x j
      rcases a _ j with u|u
      · exact List.mem_cons_of_mem _ u
      exact List.mem_cons.mpr (.inl (Except.ok.inj u).symm)
    exact h.1.length_le_of_subset s

theorem later {x : X} {e : Event X E} (a : x∈used t) : x∈used (e::t) := by
  unfold used at *
  obtain ⟨j,m,b⟩ := List.mem_filterMap.mp a
  exact List.mem_filterMap.mpr ⟨j,List.mem_cons_of_mem _ m,b⟩

#print axioms included
#print axioms trimmed
#print axioms length
#print axioms grow
#print axioms later
end Residence
end Cache
