import PairSimulation
namespace Envelope
namespace PairOracle
open Transcript
variable {m a b i j k : Nat} {q : Pool.Q} {α β Q R S T : Type}

def Can (m : Nat) (f : Nat → Q → R) (P : Nat → α → Nat → Prop) :=
  ∃ t : Tree Q R α, ∀ a ≤ m, P a (readout (f a) t) (trace (f a) t).length

theorem equivalent (m : Nat) (P : Nat → α → Nat → Prop) :
    Can m (Target.observe m) P ↔ Can m (oracle m) P := by
  constructor
  · rintro ⟨t,h⟩
    refine ⟨adapt (simpler m) t,fun a b => ?_⟩
    rw [(toBits m t a b).1,(toBits m t a b).2,List.length_map]
    exact h a b
  rintro ⟨t,h⟩
  refine ⟨adapt (richer m) t,fun a b => ?_⟩
  rw [(toWords m t a).1,(toWords m t a).2,List.length_map]
  exact h a b

#print axioms equivalent
end PairOracle
end Envelope
