import PairAdapter
namespace Envelope
namespace PairOracle
open Transcript
variable {m a b i j k : Nat} {q : Pool.Q} {α β Q R S T : Type}

def clip (m i : Nat) := if 0<i ∧ i≤m then i else 1

theorem ok (l : 0<m) (i : Nat) : Scalar.privateID m (clip m i) := by
  unfold Scalar.privateID clip
  split <;> omega

noncomputable def richer (m : Nat) : Adapter Pair Bits Pool.Q Target.Result where
  question p := if m=0 then (Pool.none,[]) else Target.test m (clip m p.1) (clip m p.2)
  recover p r := if m=0 then (false,false) else
    oracle m (Target.select m (clip m p.1) (clip m p.2) r 0) p

theorem produce (m a : Nat) (p : Pair) :
    (richer m).recover p (Target.observe m a ((richer m).question p)) = oracle m a p := by
  obtain ⟨i,j⟩ := p
  by_cases l : m=0
  · simp [l,richer,oracle,bit];omega
  have v : 0<m := by omega
  simp only [richer,ite_eq_right l,Target.identify (ok v i) (ok v j),oracle,bit]
  apply Prod.ext <;> simp only [decide_eq_decide] <;> unfold clip <;> grind

theorem toBits (m : Nat) (t : Tree Pool.Q Target.Result α) :
    ∀ a ≤ m, readout (oracle m a) (adapt (simpler m) t) = readout (Target.observe m a) t ∧
      trace (oracle m a) (adapt (simpler m) t) =
        (trace (Target.observe m a) t).map (simpler m).question :=
  fun _ h => run _ _ _ (reduce h) t

theorem toWords (m : Nat) (t : Tree Pair Bits α) :
    ∀ a, readout (Target.observe m a) (adapt (richer m) t) = readout (oracle m a) t ∧
      trace (Target.observe m a) (adapt (richer m) t) =
        (trace (oracle m a) t).map (richer m).question :=
  fun a => run _ _ _ (produce m a) t

#print axioms toBits
#print axioms toWords
end PairOracle
end Envelope
