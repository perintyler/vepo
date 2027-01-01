import HoldingTable
namespace Cache
namespace Holding
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable [DecidableEq O] [DecidableEq K] {g : List (Arc O K E)} {k : K} {s : O} {i : Nat}

theorem sub : stage g k i⊆sources g := by
  cases i with
  | zero => simp [stage]
  | succ n => exact fun _ m => (List.mem_filter.mp m).1

theorem nodup : (stage g k i).Nodup := by
  cases i with
  | zero => simp [stage]
  | succ n => exact (Holding.unique _).filter _

theorem round : s∈stage g k (i+1) ↔ s∈stage g k i ∨
    ∃ e t, relation g s e t ∧ (e=(.ok k,true) ∨ e.1≠.ok k ∧ t∈stage g k i) := by
  simp only [stage,List.mem_filter,Bool.or_eq_true,decide_eq_true_eq,List.any_eq_true,
    Bool.and_eq_true,markLaw]
  constructor
  · rintro ⟨_,m|⟨⟨a,e,t⟩,h,z,b⟩⟩
    · exact .inl m
    change a=s at z
    subst a
    exact .inr ⟨e,t,h,b⟩
  rintro (m|⟨e,t,h,b⟩)
  · exact ⟨sub m,.inl m⟩
  exact ⟨members.mpr (List.mem_map.mpr ⟨_,h,rfl⟩),.inr ⟨_,h,rfl,b⟩⟩

theorem sound (v : s∈stage g k i) : Forced (relation g) s k := by
  induction i generalizing s with
  | zero => cases v
  | succ i ih =>
    rcases round.mp v with m|⟨e,t,h,rfl|⟨u,w⟩⟩
    · exact ih m
    · exact .hit h
    exact .back h u (ih w)

#print axioms sub
#print axioms nodup
#print axioms round
#print axioms sound
end Holding
end Cache
