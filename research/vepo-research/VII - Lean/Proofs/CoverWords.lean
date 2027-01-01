import ShapeLaw
import WordScale
namespace Envelope
namespace HistoryCover
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape FixedProbe

def Trial (P : Word → Prop) (v : Word) :=
  Mixed v ∧ ∃ w, P w ∧ Face w v

def Ratio (u v : Word) :=
  ∀ i, v.length*u.count i=u.length*v.count i

def Covers (Q P : Word → Prop) :=
  ∀ v, Trial P v → ∃ u, Trial Q u ∧ ∃ f, Ratio (u.map f) v

def Agree (P : Word → Prop) (I : Nat → Prop) (H G : Row) :=
  ∀ w, P w → Seen I H G w

def Enabled (P : Word → Prop) := ∃ w, P w ∧ 2≤w.length

theorem countMany (v : Word) (k i : Nat) : (many v k).count i=k*v.count i := by
  induction k with
  | zero => simp [many]
  | succ k ih => simp [many,ih,Nat.succ_mul,Nat.add_comm]

theorem cross : Ratio u v ↔ (many u v.length).Perm (many v u.length) := by
  simp only [Ratio,List.perm_iff_count,countMany]

theorem mapped (f : Nat → Nat) (w : Word) (k : Nat) :
    (many w k).map f=many (w.map f) k := by
  induction k with
  | zero => rfl
  | succ k ih => simp [many,ih]

theorem push (r : Ratio u v) (f : Nat → Nat) : Ratio (u.map f) (v.map f) := by
  have q := (cross.mp r).map f
  simpa only [cross,List.length_map,← mapped] using q

theorem support (r : Ratio u v) (l : 0<v.length) : u⊆v := by
  intro x h
  have y := Nat.mul_pos l (List.count_pos_iff.mpr h)
  rw [r x] at y
  apply List.count_pos_iff.mp
  exact Nat.pos_of_mul_pos_left y

#print axioms cross
#print axioms push
#print axioms support
end HistoryCover
end Envelope
