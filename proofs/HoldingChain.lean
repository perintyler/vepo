import HoldingLaw
namespace Cache
namespace Holding
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

def chain (n : Nat) : List (Arc Nat Bool Unit) :=
  (List.range (n+1)).map (fun i =>
    ⟨i,if i=n then (.ok true,true) else (.ok false,false),i+1⟩)

variable {i j n : Nat}

theorem chainMem {e : Event Bool Unit} :
    relation (chain n) i e j ↔ i≤n ∧
      e=(if i=n then (.ok true,true) else (.ok false,false)) ∧ j=i+1 := by
  simp only [relation,chain,List.mem_map,List.mem_range,Arc.mk.injEq]
  constructor
  · rintro ⟨k,l,rfl,v,w⟩
    exact ⟨by omega,v.symm,w.symm⟩
  rintro ⟨l,rfl,rfl⟩
  exact ⟨i,by omega,rfl,rfl,rfl⟩

theorem layers :
    i∈stage (chain n) true j ↔ i≤n ∧ n<i+j := by
  induction j generalizing i with
  | zero => simp [stage]
  | succ j ih =>
    rw [Holding.round,ih]
    constructor
    · rintro (h|⟨e,t,a,b⟩)
      · omega
      obtain ⟨l,rfl,rfl⟩ := chainMem.mp a
      split at b
      · omega
      have := (ih (i:=i+1)).mp (b.resolve_left (by simp)).2
      omega
    rintro ⟨a,b⟩
    right
    refine ⟨_,_,chainMem.mpr ⟨a,rfl,rfl⟩,?_⟩
    split
    · exact .inl rfl
    exact .inr ⟨by simp,ih.mpr ⟨by omega,by omega⟩⟩

theorem sharp (n : Nat) :
    0∉stage (chain n) true n ∧ 0∈stage (chain n) true (n+1) := by
  rw [layers,layers];omega

#print axioms chainMem
#print axioms layers
#print axioms sharp
end Holding
end Cache
