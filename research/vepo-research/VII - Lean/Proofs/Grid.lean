import Envelope
namespace Grid

/-- Transitivity at a finite pivot c/d, allowing an infinite right endpoint. -/
theorem cross {a b c d e f : Nat} (hd : 0 < d)
    (l : a*d ≤ b*c) (r : c*f ≤ d*e) : a*f ≤ b*e := by
  apply Nat.le_of_mul_le_mul_left _ hd
  calc
    d*(a*f) = f*(a*d) := by ac_rfl
    _ ≤ f*(b*c) := Nat.mul_le_mul_left f l
    _ = b*(c*f) := by ac_rfl
    _ ≤ b*(d*e) := Nat.mul_le_mul_left b r
    _ = d*(b*e) := by ac_rfl

theorem strict {a b c d e f : Nat} (hf : 0 < f)
    (l : a*d < b*c) (r : c*f ≤ d*e) : a*f < b*e := by
  apply Nat.lt_of_mul_lt_mul_left (a:=d)
  calc
    d*(a*f) = f*(a*d) := by ac_rfl
    _ < f*(b*c) := Nat.mul_lt_mul_of_pos_left l hf
    _ = b*(c*f) := by ac_rfl
    _ ≤ b*(d*e) := Nat.mul_le_mul_left b r
    _ = d*(b*e) := by ac_rfl

def Good (A B p q a b : Nat) :=
  a ≤ A ∧ 0 < b ∧ b ≤ B+1 ∧ a*q ≤ b*p

theorem choose (A B p q : Nat) (xs : List (Nat × Nat)) :
    ∃ l d, Good A B p q l d ∧
      ∀ a b, (a,b) ∈ xs → Good A B p q a b → a*d ≤ b*l := by
  induction xs with
  | nil => exact ⟨0,1,by simp [Good],by simp⟩
  | cons x xs ih =>
    obtain ⟨l,d,h,m⟩ := ih
    obtain ⟨a,b⟩ := x
    by_cases better : Good A B p q a b ∧ l*b ≤ d*a
    · refine ⟨a,b,better.1,?_⟩
      intro i j u v
      rcases List.mem_cons.mp u with e|e
      · cases e; exact Nat.le_of_eq (Nat.mul_comm _ _)
      · exact cross h.2.1 (m i j e v) better.2
    · refine ⟨l,d,h,?_⟩
      intro i j u v
      rcases List.mem_cons.mp u with e|e
      · cases e
        have := Nat.lt_of_not_ge (fun z => better ⟨v,z⟩)
        rw [Nat.mul_comm a,Nat.mul_comm b]
        omega
      · exact m i j e v

theorem lower (A B p q : Nat) :
    ∃ l d, Good A B p q l d ∧
      ∀ a b, a ≤ A → 0 < b → b ≤ B → a*q ≤ b*p → a*d ≤ b*l := by
  obtain ⟨l,d,h,m⟩ := choose A B p q
    ((List.range (A+1)).flatMap (fun i => (List.range (B+1)).map (fun j => (i,j))))
  refine ⟨l,d,h,fun a b u v z r => m a b ?_ ⟨u,v,by omega,r⟩⟩
  exact List.mem_flatMap.mpr ⟨a,List.mem_range.mpr (by omega),
    List.mem_map.mpr ⟨b,List.mem_range.mpr (by omega),rfl⟩⟩

/-- Preserve weak and strict inequalities against one side of the box. -/
def Side (A B p q x y : Nat) :=
  ∀ a b, a ≤ A → 0 < b → b ≤ B →
    (a*q ≤ b*p → a*y ≤ b*x) ∧ (a*q < b*p → a*y < b*x)

theorem addSide {A B p q l d u v} (hq : 0 < q)
    (m : ∀ a b, a ≤ A → 0 < b → b ≤ B → a*q ≤ b*p → a*d ≤ b*l)
    (hv : 0 < v) (h : u*p ≤ v*q) : Side A B p q (l+v) (d+u) := by
  intro a b i j k
  have r : p*u ≤ q*v := by rw [Nat.mul_comm p,Nat.mul_comm q]; exact h
  constructor
  · intro le
    have t := cross hq le r
    have z := m a b i j k le
    simp only [Nat.mul_add]
    omega
  · intro lt
    have pos : 0 < u ∨ u = 0 := by omega
    have t : a*u < b*v := by
      rcases pos with p'|e
      · exact strict p' lt r
      · rw [e,Nat.mul_zero]; exact Nat.mul_pos j hv
    have z := m a b i j k (Nat.le_of_lt lt)
    simp only [Nat.mul_add]
    omega

theorem sample {D u v p q : Nat} (hu : u ≤ D) (hv : v ≤ D) (hp : 0 < p) (hq : 0 < q) :
    ∃ x y, 0 < x ∧ x ≤ D+1 ∧ 0 < y ∧ y ≤ D+1 ∧
      Side v (D-u) p q x y ∧ Side u (D-v) q p y x := by
  obtain ⟨l,d,⟨a,b,c,e⟩,lo⟩ := lower v (D-u) p q
  obtain ⟨r,t,⟨j,k,m,n⟩,hi⟩ := lower u (D-v) q p
  refine ⟨l+t,d+r,by omega,by omega,by omega,by omega,addSide hq lo k n,?_⟩
  rw [Nat.add_comm d r,Nat.add_comm l t]
  exact addSide hp hi b e

#print axioms sample
end Grid
