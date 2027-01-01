import PoolRelations
namespace Envelope
namespace Pool
open Copies Cells QueryDAG Transcript
variable {I : Nat → Prop} {E : Extension} {H G : Row}
variable {m a i j n x y : Nat} {w : Word}

abbrev Q := Extension × Word
variable {q : Q}

def Valid (m : Nat) (q : Q) :=
  Legal (vis m) q.1 ∧ (∀ x, q.1.fresh x → 4*N m ≤ x) ∧
  Over (fun x => vis m x ∨ q.1.fresh x) q.2 ∧ 2 ≤ q.2.length

def ask (m : Nat) (H : Row) (q : Q) : Scalar.Reply :=
  fun j n => Valid m q ∧ Best (Path q.1 H) q.2 j n

def free (m : Nat) (H : Row) (q : Q) (n : Nat) := ∃ j, ask m H q j n

theorem separated (b : Bound (vis m) H (4*N m)) (v : Valid m q) :
    Separate (vis m) H q.1 := by
  exact ⟨fun x h f => Nat.not_le_of_gt (b.visible x h) (v.2.1 x f),
    fun x j n h => ⟨(b.row _ _ _ h).1,fun f => Nat.not_le_of_gt (b.row _ _ _ h).2 (v.2.1 _ f)⟩⟩

theorem binaryBound (m a : Nat) : Bound (vis m) (BinaryQuery.data m a) (4*N m) := by
  constructor
  · unfold vis;intros;omega
  intro x j n h
  refine ⟨h.1,?_⟩
  unfold BinaryQuery.data BinaryQuery.sees Scalar.avail Scalar.A Scalar.B Scalar.privateID
    vis hub sink N at h
  unfold N
  omega

theorem binaryFree (m a : Nat) :
    free m (BinaryQuery.data m a) = free m (BinaryQuery.data m 0) := by
  suffices f : ∀ i j q n, free m (BinaryQuery.data m i) q n →
      free m (BinaryQuery.data m j) q n by
    funext q n;exact propext ⟨f _ _ _ _,f _ _ _ _⟩
  rintro i j q n ⟨k,v,b⟩
  obtain ⟨_,y⟩ := equalCost (p:=fun _ _ => True) (q:=fun _ _ => True)
    (separated (binaryBound m i) v) (separated (binaryBound m j) v) v.2.2.2
    (fun _ => trivial) (fun _ => trivial) (switchCost m i j) (switchCost m j i) b
  exact ⟨_,v,y⟩

theorem behavior (v : Valid m q) (b : Best (Path q.1 (row m 0)) q.2 j n) (a : Nat) :
    ∃ i, Best (Path q.1 (row m a)) q.2 i n ∧ Loss (sink m a) j i :=
  liftLoss (separated (bounded m 0) v) (separated (bounded m a) v) v.2.2.2
    (graphLoss m a) (graphBack m a) b

theorem graphFree (m a : Nat) : free m (row m a) = free m (row m 0) := by
  funext q n
  apply propext
  constructor
  · rintro ⟨i,v,b⟩
    have r : ∀ i, Loss (sink m a) i i := fun _ => ⟨Nat.le_refl _,fun _ => rfl⟩
    obtain ⟨_,y⟩ := equalCost (p:=fun i j => j≤i)
      (separated (bounded m a) v) (separated (bounded m 0) v) v.2.2.2
      (fun i => Nat.le_refl i) r (graphBack m a) (graphLoss m a) b
    exact ⟨_,v,y⟩
  rintro ⟨_,v,b⟩
  obtain ⟨_,y,_⟩ := behavior v b a
  exact ⟨_,v,y⟩

#print axioms graphFree
#print axioms binaryFree
end Pool
end Envelope
