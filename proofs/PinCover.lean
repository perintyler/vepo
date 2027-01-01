import Std
namespace Pins
abbrev Input (V : Type) := V → Bool
abbrev Graph (V : Type) := List (V × V)

variable {V W : Type} {G : Graph V} {k n : Nat}

open Classical in
noncomputable def count {α : Type} (P : α → Prop) (xs : List α) :=
  (xs.filter fun e => decide (P e)).length

def Fixed (R : Input V → Prop) (e : V × V) :=
  ∃ b, ∀ x, R x → x e.1 = b ∧ x e.2 = b

noncomputable def credit (G : Graph V) (R : Input V → Prop) := count (Fixed R) G
noncomputable def defect (G : Graph V) (x : Input V) := count (fun e => x e.1 = x e.2) G
noncomputable def common (G : Graph V) (x y : Input V) := credit G (fun z => z=x ∨ z=y)

theorem more {α : Type} {P Q : α → Prop} {l : List α} (h : ∀ i, i ∈ l → P i → Q i) :
    count P l ≤ count Q l := by
  classical
  induction l with
  | nil => exact Nat.le_refl 0
  | cons i l ih =>
    have m := ih (fun j a => h j (by simp [a]))
    have f := h i (by simp)
    unfold count at *
    by_cases p : P i <;> by_cases q : Q i <;> simp [p,q] <;> first | omega | grind

theorem subset {R S : Input V → Prop} (h : ∀ x, S x → R x) :
    credit G R ≤ credit G S :=
  more (fun _ _ ⟨b,u⟩ => ⟨b,fun x z => u x (h x z)⟩)

theorem valid {R : Input V → Prop} {x : Input V} (h : R x) :
    credit G R ≤ defect G x :=
  more (fun _ _ ⟨_,u⟩ => (u x h).1.trans (u x h).2.symm)

theorem share {R : Input V → Prop} {x y : Input V} (a : R x) (b : R y) :
    credit G R ≤ common G x y := by
  apply subset
  rintro _ (rfl|rfl) <;> assumption

theorem left (x y : Input V) : common G x y ≤ defect G x :=
  valid (R:=fun z => z=x ∨ z=y) (.inl rfl)

def Family (G : Graph V) (k n : Nat) :=
  ∃ f : Fin n → Input V, (∀ i, defect G (f i) ≤ k) ∧
    ∀ i j, k ≤ common G (f i) (f j) → i=j

def Covers (G : Graph V) (k m : Nat) :=
  ∃ R : Nat → Input V → Prop, (∀ x, ∃ i, i < m ∧ R i x) ∧
    ∀ i, i < m → k ≤ credit G (R i)

theorem lower {m : Nat} (f : Family G k n) (h : Covers G k m) : n ≤ m := by
  obtain ⟨a,_,sep⟩ := f
  obtain ⟨R,w,b⟩ := h
  let t (i : Fin n) := Classical.choose (w (a i))
  have p (i : Fin n) : t i < m ∧ R (t i) (a i) := Classical.choose_spec (w (a i))
  have inj (i j : Fin n) (e : t i=t j) : i=j :=
    sep i j (Nat.le_trans (b _ (p i).1) (share (p i).2 (by rw [e];exact (p j).2)))
  have nd : ((List.finRange n).map t).Nodup := List.Pairwise.map _
    (fun i j ne eq => ne (inj i j eq)) (List.nodup_finRange n)
  have sub : (List.finRange n).map t ⊆ List.range m := by
    intro u z
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp z
    exact List.mem_range.mpr (p i).1
  simpa using nd.length_le_of_subset sub

#print axioms lower
end Pins
