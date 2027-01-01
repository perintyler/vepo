import BeliefTwo
namespace Cache
namespace Belief
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

theorem withError [Nonempty E] {n d : Nat} :
    ExistsRule n d E one one id ↔ n≤d+2 := by
  rw [Preview.law]
  constructor
  · rintro ⟨_,h⟩
    apply Nat.le_of_not_gt
    intro z
    have s : ∀ y∈[true,false], Eligible one id y :=
      fun y _ => ⟨y,rfl,by simp [Fits,one]⟩
    have b := h [true,false] (by decide) (by simp;omega) s
    have : 2≤1 := b.2.1
    omega
  intro l
  constructor
  · intro p v _
    apply shrink (p:=p) v (distinct ..)
    intro y m
    obtain ⟨x,h,rfl⟩ := Cache.mem.mp m
    exact h
  intro ks u b h
  refine ⟨u,by change ks.length≤1;omega,?_⟩
  change (ks.map (fun _ => 0)).sum≤0
  clear u b h
  induction ks with
  | nil => simp
  | cons k ks ih => simpa using ih

theorem contrast :
    ExistsRule 4 1 Empty one one id ∧ ¬ExistsRule 4 1 Unit one one id :=
  ⟨noError 4,fun v => (by decide : ¬4≤1+2) (withError.mp v)⟩

#print axioms withError
#print axioms contrast
end Belief
end Cache
