import DecideFull
namespace Counts
namespace Examples

def fractional : System Nat := [
  ⟨fun i => if i=0 then 2 else 0,1⟩,
  ⟨fun i => if i=0 then -2 else 1,0⟩]

theorem scaling :
    solve [1] (project 0 fractional) = some [2] ∧
    Solves [1] [1] (project 0 fractional) ∧
    solve [0,1] fractional = some [1,4] ∧
    Solves [0,1] [1,2] fractional ∧
    ∀ n, ¬ Solves [0,1] [n,1] fractional := by
  refine ⟨by decide,by simp [Solves,project,cancel,fractional,blend,dot,Holds];decide,by decide,
    by simp [Solves,fractional,dot,Holds],?_⟩
  intro n h
  simp [Solves,fractional,Holds,dot] at h
  omega

theorem signedFailure :
    (∃ y : Nat, 1 ≤ y ∧ y ≤ 1) ∧
      ¬ ∃ x y : Nat, 1 ≤ 2*x ∧ 2*x ≤ y ∧ y ≤ 1 := by
  exact ⟨⟨1,by decide⟩,by omega⟩

#print axioms scaling
#print axioms signedFailure
end Examples
end Counts

namespace Envelope
namespace Winners
namespace Examples

def tri (s t : Nat) : Table := fun x i =>
  ([[s,5,t,5],[6,4,5,5],[5,6,4,5]][x]?).bind fun r => r[i]?

def possible (s t : Nat) := can (tri s t) [0,1,2] [0,1,2,3] [0,1,2] 3

def edgeTable : Table := fun x i =>
  if x ≤ i ∧ i < 2 then some (i-x) else none

theorem switch :
    full false edgeTable [0,1] [0,1] [0,0] [0,0,0,0] = true ∧
    full true edgeTable [0,1] [0,1] [0,0] [0,0,0,0] = false := by
  decide +kernel

#print axioms switch
end Examples
end Winners
end Envelope
