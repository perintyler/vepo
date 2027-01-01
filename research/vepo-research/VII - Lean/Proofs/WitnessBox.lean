import MassCover
namespace Pins
namespace Trade

variable {V W : Type}

def first (R : Input (Sum V W) → Prop) (x : Input V) :=
  ∃ z, R z ∧ z ∘ Sum.inl = x
def second (R : Input (Sum V W) → Prop) (y : Input W) :=
  ∃ z, R z ∧ z ∘ Sum.inr = y

theorem creditJoin (G : Graph V) (H : Graph W) (R : Input (Sum V W) → Prop) :
    credit (join G H) R = credit G (first R) + credit H (second R) := by
  apply Nat.le_antisymm
  · unfold credit
    rw [add]
    apply Nat.add_le_add
    · apply more
      rintro _ _ ⟨b,h⟩
      refine ⟨b,?_⟩
      rintro _ ⟨z,u,rfl⟩
      exact h z u
    · apply more
      rintro _ _ ⟨b,h⟩
      refine ⟨b,?_⟩
      rintro _ ⟨z,u,rfl⟩
      exact h z u
  · exact accumulate (fun z u => ⟨z,u,rfl⟩) (fun z u => ⟨z,u,rfl⟩)

def cross (xs : List (Input V)) (ys : List (Input W)) :=
  xs.flatMap (fun x => ys.map (fun y => Sum.elim x y))

theorem volume (xs : List (Input V)) (ys : List (Input W)) :
    (cross xs ys).length = xs.length * ys.length := by
  induction xs with
  | nil => simp [cross]
  | cons x xs ih =>
    unfold cross at *
    simp [ih,Nat.add_mul,Nat.add_comm]

theorem rectangle (R : Input (Sum V W) → Prop)
    (xs : List (Input V)) (ys : List (Input W)) :
    count R (cross xs ys) ≤ count (first R) xs * count (second R) ys := by
  induction xs with
  | nil => simp [cross,count]
  | cons x xs ih =>
    have eq : cross (x::xs) ys = ys.map (Sum.elim x) ++ cross xs ys := rfl
    rw [eq,unite]
    by_cases a : first R x
    · rw [yes _ _ _ a,Nat.add_mul,Nat.one_mul]
      apply Nat.add_le_add _ ih
      have f : count R (ys.map (Sum.elim x)) =
          count (fun y => R (Sum.elim x y)) ys := by simp [count,List.filter_map,Function.comp_def]
      rw [f]
      exact more (fun y _ h => ⟨_,h,rfl⟩)
    · rw [no _ _ _ a]
      have b : count R (ys.map (Sum.elim x)) = 0 := by
        apply Nat.eq_zero_of_not_pos
        intro p
        obtain ⟨z,h,m⟩ := counted.mp p
        obtain ⟨y,_,rfl⟩ := List.mem_map.mp h
        exact a ⟨_,m,rfl⟩
      rwa [b,Nat.zero_add]

theorem projections {R : Input (Sum V W) → Prop} {xs : List (Input V)} {ys : List (Input W)}
    (h : 0 < count R (cross xs ys)) :
    0 < count (first R) xs ∧ 0 < count (second R) ys := by
  have l := Nat.lt_of_lt_of_le h (rectangle R xs ys)
  exact ⟨Nat.pos_of_mul_pos_right l,Nat.pos_of_mul_pos_left l⟩

#print axioms rectangle
end Trade
end Pins
