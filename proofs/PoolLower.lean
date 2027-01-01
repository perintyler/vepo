import PoolOracle
namespace Envelope
namespace Pool
open Copies Cells QueryDAG Transcript
variable {I : Nat → Prop} {E : Extension} {H G : Row}
variable {m a i j n x y : Nat} {w : Word}

abbrev deep (m a : Nat) := ask m (row m a)

theorem insulated {q : Q} (h : ¬∃ n, deep m 0 q (sink m a) n) :
    deep m 0 q = deep m a q := by
  have f (j n) (b : deep m 0 q j n) : deep m a q j n := by
    obtain ⟨i,p,_,v⟩ := behavior b.1 b.2 a
    obtain rfl := v (fun e => h ⟨n,e ▸ b⟩)
    exact ⟨b.1,p⟩
  funext j n;apply propext
  refine ⟨f j n,fun b => ?_⟩
  have t : free m (row m 0) q n := by rw [← graphFree m a];exact ⟨j,b⟩
  obtain ⟨i,u⟩ := t
  obtain rfl := (unique (f i n u).2 b.2).1
  exact u

open Classical in
noncomputable def tag (m : Nat) (q : Q) : Nat :=
  if h : ∃ i n, deep m 0 q (sink m i) n then h.choose else 0

theorem hit {q : Q} (h : deep m 0 q ≠ deep m i q) : tag m q=i := by
  have d : ∃ n, deep m 0 q (sink m i) n :=
    Classical.byContradiction fun e => h (insulated e)
  have y : ∃ j n, deep m 0 q (sink m j) n := ⟨i,d⟩
  obtain ⟨_,_,b⟩ := d
  obtain ⟨_,_,p⟩ := y.choose_spec
  rw [tag,dite_eq_left y]
  exact Nat.add_left_cancel (unique p b).1

abbrev Plan := List Pricing.Seed → (Q → Nat → Prop) → Tree Q Scalar.Reply Word
def run (f : Plan) (m a : Nat) := f (book m) (free m (row m a))
def Accurate (m : Nat) (f : Plan) :=
  ∀ a ≤ m, ∀ i, i ∈ readout (deep m a) (run f m a) ↔ Goal m a i

theorem lowerBound {f : Plan} (l : 0<m) (h : Accurate m f) :
    m ≤ (trace (deep m 0) (run f m 0)).length := by
  have apart (i : Nat) (y : i ∈ PrivateQuery.labels m) :
      readout (deep m 0) (run f m 0) ≠ readout (deep m i) (run f m 0) := by
    obtain ⟨p,q⟩ := PrivateQuery.listed.mp y
    have r := (h 0 (Nat.zero_le _) (sink m i)).mpr ((sinkLaw l).mpr
      (Or.inr ⟨⟨p,q⟩,Ne.symm (Nat.ne_of_gt p)⟩))
    intro e
    have z : run f m i = run f m 0 := by rw [run,graphFree,run]
    rw [e,← z] at r
    have g := (sinkLaw l).mp ((h i q _).mp r)
    unfold Scalar.A at g
    omega
  have z := Transcript.count (deep m 0) (deep m) (run f m 0) (PrivateQuery.labels m)
    (tag m) List.nodup_range' (fun _ _ _ e => hit e) apart
  simpa [PrivateQuery.labels] using z


#print axioms lowerBound
end Pool
end Envelope
