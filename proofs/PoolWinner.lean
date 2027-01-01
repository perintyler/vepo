import PoolTotal
namespace Envelope
namespace Pool
open Copies Cells QueryDAG Transcript
variable {I : Nat → Prop} {E : Extension} {H G : Row}
variable {m a i j n x y : Nat} {w : Word}

abbrev shallow (m a : Nat) := ask m (BinaryQuery.data m a)

def winner (m a : Nat) := if a=0 then Scalar.B m else a

theorem pooled (l : 0<m) (h : a≤m) :
    shallow m a (trial m) (sink m (winner m a)) 6 := by
  have c : candidate m (winner m a) := by
    unfold candidate winner Scalar.privateID
    grind
  refine ⟨valid m,(total l c).mpr ?_,fun j n z => ?_⟩
  · unfold winner BinaryQuery.right
    grind
  obtain ⟨i,rfl,b⟩ := sinkSum z
  have t := (total l b).mp z
  unfold Before sink winner BinaryQuery.right Scalar.A Scalar.B Scalar.privateID at *
  grind

theorem privateHit (p : Scalar.privateID m i) (h : a≤m) :
    shallow m a (trial m) (sink m i) 6 ↔ i=a := by
  have b := pooled (Nat.lt_of_lt_of_le p.1 p.2) h
  have t := p.1
  have g := p.2
  constructor
  · intro y
    have f := (unique y.2 b.2).1
    unfold winner sink Scalar.B at f
    grind
  rintro rfl
  simpa [winner,Nat.ne_of_gt t] using b

def seek (f : Plan) (m a : Nat) :=
  f (BinaryQuery.book m) (free m (BinaryQuery.data m a))
def Correct (m : Nat) (f : Plan) :=
  ∀ a ≤ m, ∀ j, j ∈ readout (shallow m a) (seek f m a) ↔ BinaryQuery.Goal m a j

open Classical in
noncomputable def one (m : Nat) : Plan := fun _ _ =>
  .ask (trial m) (fun r => .stop ((Scalar.A m ::
    (PrivateQuery.labels m).filter (fun i => decide (¬r (sink m i) 6))).map (sink m)))

theorem works (l : 0<m) : Correct m (one m) := by
  intro a h j
  rw [seek,one,readout,readout,BinaryQuery.minima l,List.mem_map]
  apply exists_congr
  intro i
  simp only [List.mem_cons,List.mem_filter,decide_eq_true_eq,PrivateQuery.listed]
  by_cases p : Scalar.privateID m i
  · rw [privateHit p h]
    unfold Scalar.privateID at *
    grind
  unfold Scalar.privateID at *
  grind

#print axioms pooled
#print axioms works
end Pool
end Envelope
