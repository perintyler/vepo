import BinaryTag
namespace Envelope
namespace BinaryQuery
open Copies Cells Pricing SignedFace
variable {m a j x y z i k n : Nat} {w s u v : Word}

open QueryDAG

open Transcript

theorem sinkLaw (l : 0<m) : Goal m a (sink m i) ↔
    i=Scalar.A m ∨ Scalar.privateID m i ∧ a≠i := by
  simp [minima l,sink]

abbrev Strategy := List Seed → (Word → Nat → Prop) → Tree Word Scalar.Reply Word
def run (f : Strategy) (m a : Nat) := f (book m) (totals m a)
def Accurate (m : Nat) (f : Strategy) :=
  ∀ a ≤ m, ∀ i, i ∈ readout (reply m a) (run f m a) ↔ Goal m a i

theorem lowerBound {f : Strategy} (l : 0<m) (h : Accurate m f) :
    m ≤ (trace (reply m 0) (run f m 0)).length := by
  have apart (i : Nat) (y : i ∈ PrivateQuery.labels m) :
      readout (reply m 0) (run f m 0) ≠ readout (reply m i) (run f m 0) := by
    obtain ⟨p,q⟩ := PrivateQuery.listed.mp y
    have r := (h 0 (Nat.zero_le _) (sink m i)).mpr ((sinkLaw l).mpr
      (Or.inr ⟨⟨p,q⟩,Ne.symm (Nat.ne_of_gt p)⟩))
    intro e
    have z : run f m i = run f m 0 := by rw [run,scalar,run]
    rw [e,← z] at r
    have g := (sinkLaw l).mp ((h i q _).mp r)
    unfold Scalar.A at g
    omega
  have z := Transcript.count (reply m 0) (reply m) (run f m 0) (PrivateQuery.labels m)
    (tag m) List.nodup_range'
      (fun _ _ b e => Classical.byContradiction fun z => e (insulated (PrivateQuery.listed.mp b) z)) apart
  simpa [PrivateQuery.labels] using z

theorem probe (p : Scalar.privateID m i) :
    reply m a [0,twin m,i] (sink m i) 4 ↔ a≠i := by
  have o : Over (vis m) [0,twin m,i] := by
    simp [Over,vis,twin,N]
    unfold Scalar.privateID at p
    omega
  have d : Mixed [0,twin m,i] := ⟨0,by simp,twin m,by simp,by unfold twin;omega⟩
  have r : QueryDAG.project m [0,twin m,i] = [0,0,i] := by
    unfold Scalar.privateID at p
    simp [QueryDAG.project,source,twin,show i≠m+2 by omega]
  obtain ⟨b,t⟩ := p
  have g := Nat.ne_of_gt b
  have z : i≠Scalar.B m := by unfold Scalar.B;omega
  constructor
  · rintro ⟨_,u⟩ rfl
    have k := ((sum o).mp u.1).2
    simp [amount,r,right,t,Scalar.zeros,g] at k
  intro y
  refine ⟨by simp,?_,fun j n h => ?_⟩
  · apply (sum o).mpr
    constructor
    · intro x q
      refine ⟨o _ q,inside (o _ q),.inr (.inr ⟨⟨b,t⟩,?_⟩)⟩
      simp [source,twin] at *
      grind
    simp [amount,right,z,Ne.symm y,r,Scalar.rest,g]
  obtain ⟨k,rfl⟩ := shared d h
  obtain ⟨f,e⟩ := (sum o).mp h
  have u := (f i (by simp)).2.2
  simp [source,show i≠m+2 by omega,g] at u
  simp [amount,r,Scalar.zeros,Scalar.rest,g] at e
  unfold Before sink Scalar.A Scalar.B at *
  grind

#print axioms lowerBound
#print axioms probe
end BinaryQuery
end Envelope
