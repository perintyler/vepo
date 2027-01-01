import DoubleOptimum
namespace Envelope
namespace Target
open QueryDAG Transcript Pool
variable {m a b i j k x y n : Nat} {w : Word} {q : Q} {E : Extension} {α : Type}

def Allowed (m : Nat) (q : Q) :=
  Legal (vis m) q.1 ∧ Separate (vis m) (row m 0) q.1 ∧
  Over (fun x => vis m x ∨ q.1.fresh x) q.2

theorem change (s : Separate (vis m) (row m a) E) (b : Nat) :
    Separate (vis m) (row m b) E := by
  refine ⟨s.1,fun x y n h => ⟨h.1,?_⟩⟩
  obtain ⟨k,g⟩ := DoubleQuery.routes (Path.old (E:=E) h) a
  exact (s.2 x y k ((fromOld s h.1).mp g)).2

theorem widen (v : DoubleQuery.Allowed m q) : Allowed m q := by
  have t := bounded m 0
  exact ⟨v.1,⟨fun x u f => Nat.not_le_of_gt (t.visible x u) (v.2.1 x f),
    fun x i n r => ⟨r.1,fun f => Nat.not_le_of_gt (t.row _ _ _ r).2 (v.2.1 _ f)⟩⟩,v.2.2⟩

def Valid (m : Nat) (q : Q) := Allowed m q ∧ 2 ≤ q.2.length
def deep (m a : Nat) (q : Q) : Scalar.Reply :=
  fun j n => Valid m q ∧ Best (Path q.1 (row m a)) q.2 j n
def totals (m a : Nat) (q : Q) (n : Nat) := ∃ i, deep m a q i n

theorem behavior (v : Valid m q) (b : Best (Path q.1 (row m 0)) q.2 j n) (a : Nat) :
    ∃ i, Best (Path q.1 (row m a)) q.2 i n ∧ Loss (sink m a) j i :=
  liftLoss v.1.2.1 (change v.1.2.1 a) v.2
    (graphLoss m a) (graphBack m a) b

theorem graphFree (m a : Nat) : totals m a = totals m 0 := by
  funext q n
  apply propext
  constructor
  · rintro ⟨i,v,b⟩
    have r : ∀ i, Loss (sink m a) i i := fun _ => ⟨Nat.le_refl _,fun _ => rfl⟩
    obtain ⟨_,y⟩ := equalCost (p:=fun i j => j≤i)
      (change v.1.2.1 a) v.1.2.1 v.2
      (fun i => Nat.le_refl i) r (graphBack m a) (graphLoss m a) b
    exact ⟨_,v,y⟩
  rintro ⟨_,v,b⟩
  obtain ⟨_,y,_⟩ := behavior v b a
  exact ⟨_,v,y⟩

theorem insulated {q : Q} (h : ¬∃ n, deep m 0 q (sink m a) n) :
    deep m 0 q = deep m a q := by
  have f (j n) (b : deep m 0 q j n) : deep m a q j n := by
    obtain ⟨i,p,_,v⟩ := behavior b.1 b.2 a
    obtain rfl := v (fun e => h ⟨n,e ▸ b⟩)
    exact ⟨b.1,p⟩
  funext j n;apply propext
  refine ⟨f j n,fun b => ?_⟩
  have t : totals m 0 q n := by rw [← graphFree m a];exact ⟨j,b⟩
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


#print axioms graphFree
#print axioms hit
end Target
end Envelope
