import HoldingRound
namespace Cache
namespace Holding
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable [DecidableEq O] [DecidableEq K] {g : List (Arc O K E)} {k : K} {s : O} {i : Nat}

theorem stable (v : stage g k (i+1)⊆stage g k i) (h : Forced (relation g) s k) :
    s∈stage g k i := by
  induction h with
  | hit e => exact v (round.mpr (.inr ⟨_,_,e,.inl rfl⟩))
  | back e b _ ih => exact v (round.mpr (.inr ⟨_,_,e,.inr ⟨b,ih v⟩⟩))

theorem gain (h : Forced (relation g) s k) (m : s∉stage g k i) :
    (stage g k i).length+1≤(stage g k (i+1)).length := by
  have e : ∃ t, t∈stage g k (i+1) ∧ t∉stage g k i := by
    apply Classical.byContradiction
    intro z
    exact m (stable (fun t a => Classical.byContradiction (fun b => z ⟨t,a,b⟩)) h)
  obtain ⟨t,v,u⟩ := e
  have d := List.nodup_cons.mpr ⟨u,nodup⟩
  apply d.length_le_of_subset
  intro y b
  rcases List.mem_cons.mp b with rfl|b
  · exact v
  exact round.mpr (.inl b)

theorem lower (h : Forced (relation g) s k) (m : s∉stage g k i) :
    i≤(stage g k i).length := by
  induction i with
  | zero => omega
  | succ i ih =>
    have a : s∉stage g k i := fun b => m (round.mpr (.inl b))
    exact Nat.le_trans (Nat.succ_le_succ (ih a)) (gain h a)

theorem complete (h : Forced (relation g) s k) :
    s∈stage g k (sources g).length := by
  apply Classical.byContradiction
  intro m
  have lo := lower h m
  have b := gain h m
  have u : (stage g k ((sources g).length+1)).length≤(sources g).length :=
    nodup.length_le_of_subset sub
  omega

#print axioms stable
#print axioms gain
#print axioms lower
#print axioms complete
end Holding
end Cache
