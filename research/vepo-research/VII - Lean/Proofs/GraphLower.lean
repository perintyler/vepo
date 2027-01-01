import GraphMinima
namespace Envelope
namespace QueryDAG
open Copies Pricing SignedFace Cells
variable {m a j x y z i k n : Nat} {w : Word}

open Transcript

theorem sinkLaw (l : 0<m) : Goal m a (sink m i) ↔
    i=Scalar.A m ∨ Scalar.privateID m i ∧ a≠i := by
  simp [minima l,sink,Scalar.names l]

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
    (fun w => Scalar.tag m (project m w)) List.nodup_range'
      (fun _ _ _ e => Scalar.hit (fun t => e (insulated t))) apart
  simpa [PrivateQuery.labels] using z

theorem probe (p : Scalar.privateID m i) :
    reply m a [0,twin m,i] (sink m i) 5 ↔ a≠i := by
  have o : Over (vis m) [0,twin m,i] := by
    simp [Over,vis,twin,N]
    unfold Scalar.privateID at p
    omega
  have d : Mixed [0,twin m,i] := ⟨0,by simp,twin m,by simp,by unfold twin;omega⟩
  have r : project m [0,twin m,i] = [0,0,i] := by
    unfold Scalar.privateID at p
    simp [project,source,twin,show i≠m+2 by omega]
  rw [← Scalar.test p]
  constructor
  · rintro ⟨_,b⟩
    obtain ⟨k,g,e⟩ := down o b
    rw [r] at g
    simp at e
    exact ⟨by simp,by rw [show 2=k by omega];exact g⟩
  rintro ⟨_,b⟩
  rw [← r] at b
  exact ⟨by simp,raise o d b⟩

#print axioms lowerBound
#print axioms probe
end QueryDAG
end Envelope
