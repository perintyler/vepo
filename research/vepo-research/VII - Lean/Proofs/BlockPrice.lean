import BlockExchange
namespace Envelope
namespace Competition
open Prefix MaxKey Copies Residual
variable {H : Row} {I : Nat → Prop} {u v w z : Word} {i j m n B : Nat}

theorem change (p : Picks H w i) (f : Common H z i) (q : Picks H (w++z) j) :
    cost H z j ≤ cost H z i ∧
    cost H w i ≤ cost H (w++z) j ∧ cost H (w++z) j ≤ cost H w i + cost H z i := by
  obtain ⟨a,b⟩ := (pick p.1).mp p
  obtain ⟨c,d⟩ := (pick q.1).mp q
  have := b j (join.mp c).1
  have := d i (join.mpr ⟨a,f⟩)
  simp only [added,Before] at *
  omega

theorem small {x y k : Nat} (a : k < m) (b : m*x ≤ m*y+k) : x ≤ y := by
  apply Classical.byContradiction
  intro h
  have := Nat.mul_le_mul_left m (show y+1 ≤ x by omega)
  rw [Nat.mul_succ] at this
  omega

theorem oneBlock (p : Picks H (copies u m ++ w) i) (f : Common H z i)
    (q : Picks H (copies u m ++ (w++z)) j) (d : cost H z i < m)
    (p' : Picks H (copies v m ++ w) i) (q' : Picks H (copies v m ++ (w++z)) j) :
    EqualAt H u v i j := by
  rw [← List.append_assoc] at q q'
  obtain ⟨_,a,b⟩ := change p f q
  obtain ⟨_,c,e⟩ := change p' f q'
  simp only [added,price] at a b c e
  apply Nat.le_antisymm
  · apply small d
    rw [Nat.mul_add,Nat.mul_add]
    omega
  · apply small d
    rw [Nat.mul_add,Nat.mul_add]
    omega

theorem grow (a : Over I u) (b : Over I v) (t : OldOnly H I u v)
    (o : Over I w) (r : Over I z) (p : Picks H (copies u m ++ w) i)
    (f : Common H z i) (d : cost H z i < m) (n : Nat) :
    ∃ j, Picks H (copies u m ++ (w++copies z n)) j ∧ EqualAt H u v i j := by
  induction n generalizing w i with
  | zero => exact ⟨i,by simpa [copies],by unfold EqualAt;omega⟩
  | succ n ih =>
    have h := join.mpr ⟨((pick p.1).mp p).1,f⟩
    obtain ⟨j,k,e⟩ := attain (realize h)
    have l := p.1
    have q : Picks H ((copies u m++w)++z) j :=
      ⟨by simp only [List.length_append] at l ⊢;omega,k,e⟩
    have low := (change p f q).1
    have fj := (join.mp (common e.1)).2
    rw [List.append_assoc] at q
    have eq := oneBlock p f q d ((exchange a b t o m).mp p)
      ((exchange a b t (overAppend o r) m).mp q)
    obtain ⟨y,g,h'⟩ := ih (overAppend o r) q fj (by omega)
    exact ⟨y,by simpa only [copies,List.append_assoc] using g,equalTrans eq h'⟩

#print axioms grow
end Competition
end Envelope
