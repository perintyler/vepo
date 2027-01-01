import PrivateAnswer
import Transcript
namespace Envelope
namespace PrivateQuery
open Copies Cells Pricing SignedFace
variable {m a i j k n x : Nat} {w : Word}

open Transcript

open Classical in
noncomputable def target (m : Nat) (w : Word) : Nat :=
  if h : ∃ i n, reply m 0 w i n then h.choose else 0

theorem detected (h : reply m 0 w ≠ reply m i w) :
    ∃ n, reply m 0 w i n :=
  Classical.byContradiction (fun e => h (insulated e))

theorem tag (h : reply m 0 w ≠ reply m i w) : target m w = i := by
  obtain ⟨r,l,b⟩ := detected h
  have y : ∃ j n, reply m 0 w j n := ⟨i,r,l,b⟩
  obtain ⟨_,_,p⟩ := y.choose_spec
  rw [target,dite_eq_left y]
  exact (unique p b).1

theorem witness {A : Type} (t : Tree Word Reply A)
    (h : readout (reply m 0) t ≠ readout (reply m i) t) :
    ∃ w ∈ trace (reply m 0) t, ∃ n, reply m 0 w i n := by
  apply Classical.byContradiction
  intro e
  exact h (stable _ _ t (fun w l => insulated (fun f => e ⟨w,l,f⟩)))

theorem necessary {A : Type} (t : Tree Word Reply A)
    (h : ∀ i ∈ labels m, readout (reply m 0) t ≠ readout (reply m i) t) :
    (retained (saved m) [0]).length ≤ (trace (reply m 0) t).length := by
  have y := Transcript.count (reply m 0) (reply m) t (labels m) (target m)
    List.nodup_range' (fun _ _ _ e => tag e) h
  rwa [← listOfOwners,List.length_map] at y

def Goal (m a i : Nat) :=
  ∃ z, Face (visible m) (data m a) [0] [0] [] i z

theorem lost (l : 2 ≤ m) (h : i ∈ labels m) : Goal m 0 i ∧ ¬ Goal m i i := by
  refine ⟨⟨2,(sensitive h).1⟩,?_⟩
  rintro ⟨z,_,e,b⟩
  have t : ∃ k ∈ labels m, k ≠ i := by
    by_cases g : i=1
    · exact ⟨2,listed.mpr (by omega),by omega⟩
    exact ⟨1,listed.mpr (by omega),Ne.symm g⟩
  obtain ⟨k,u,v⟩ := t
  have y := b _ ((available i).mpr u)
  simp [value i h] at e
  simp [value i u,Ne.symm v] at y
  omega

abbrev Strategy := List Seed → Tree Word Reply Word

def Accurate (m : Nat) (f : Strategy) :=
  ∀ a ≤ m, ∀ i, i ∈ readout (reply m a) (f (saved m)) ↔ Goal m a i

theorem lowerBound {f : Strategy} (l : 2 ≤ m) (h : Accurate m f) :
    m ≤ (trace (reply m 0) (f (saved m))).length := by
  have z : (retained (saved m) [0]).length = m := by
    simpa [labels] using congrArg List.length (listOfOwners m)
  refine Nat.le_trans (Nat.le_of_eq z.symm) (necessary _ ?_)
  intro i y e
  have r := (h 0 (Nat.zero_le _) i).mpr (lost l y).1
  rw [e] at r
  exact (lost l y).2 ((h i (listed.mp y).2 i).mp r)

#print axioms lowerBound
end PrivateQuery
end Envelope
