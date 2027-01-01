import PoolDeep
namespace Envelope
namespace Pool
open Copies Cells QueryDAG Transcript
variable {I : Nat → Prop} {E : Extension} {H G : Row}
variable {m a i j n x y : Nat} {w : Word}

def top (m : Nat) := 4*N m
def join (m : Nat) : Extension :=
  ⟨fun x => x=top m,fun _ => PrivateQuery.labels m⟩
def trial (m : Nat) : Q := (join m,[0,top m,top m])

theorem eligible (p : Scalar.privateID m i) : vis m i ∧ source m i=i := by
  unfold Scalar.privateID at p
  unfold vis N source
  grind

theorem valid (m : Nat) : Valid m (trial m) := by
  have z : vis m 0 := by unfold vis N;omega
  refine ⟨⟨⟨top m+1,?_⟩,id,?_⟩,?_,?_,by simp [trial]⟩
  · rintro x rfl;omega
  · intro x f y p
    exact .inl (eligible (PrivateQuery.listed.mp p)).1
  · rintro x rfl;exact Nat.le_refl _
  simp [trial,Over,join,z]

theorem splitTop (n : Nat) :
    Path (join m) (BinaryQuery.data m a) (top m) j n ↔
      (j=top m ∧ n=0) ∨
      ∃ i, Scalar.privateID m i ∧ ∃ k, BinaryQuery.data m a i j k ∧ n=k+1 := by
  have s : Separate (vis m) (BinaryQuery.data m a) (join m) :=
    separated (binaryBound m a) (valid m)
  rw [branch s rfl]
  refine or_congr Iff.rfl ?_
  apply exists_congr
  intro i
  change (i ∈ PrivateQuery.labels m ∧ _) ↔ _
  rw [PrivateQuery.listed]
  apply and_congr_right
  intro p
  simp only [fromOld s (eligible p).1]

theorem sinkSum (h : Sum (Path (join m) (BinaryQuery.data m a)) [0,top m,top m] j n) :
    ∃ i, j=sink m i ∧ (i=Scalar.A m ∨ i=Scalar.B m ∨ Scalar.privateID m i) := by
  have s : Separate (vis m) (BinaryQuery.data m a) (join m) :=
    separated (binaryBound m a) (valid m)
  obtain ⟨k,_,v,b,_⟩ := h
  have r := (fromOld s (show vis m 0 by unfold vis N;omega)).mp v
  have f := (binaryBound m a).row _ _ _ r
  obtain ⟨p,_,u,_⟩ := b
  rcases (splitTop _).mp u with ⟨rfl,_⟩|⟨i,t,q,g,_⟩
  · unfold top at f;omega
  have d : Mixed [0,i] := ⟨0,by simp,i,by simp,Ne.symm (Nat.ne_of_gt t.1)⟩
  have y : Sum (BinaryQuery.data m a) [0,i] j (k+q) :=
    ⟨k,q,r,⟨q,0,g,rfl,by omega⟩,rfl⟩
  obtain ⟨x,rfl⟩ := BinaryQuery.shared d y
  have z := ((BinaryQuery.atSink r.1).mp r).1.2.2
  exact ⟨_,rfl,z.imp_right (fun h => h.imp_right And.left)⟩

#print axioms sinkSum
end Pool
end Envelope
