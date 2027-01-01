import LiveRows
namespace Resident

abbrev Step := Nat → Nat → Prop

def Can (E : Step) (a b : Nat) := a = b ∨ (a < b ∧ E a b)
def Extend (E : Step) (n : Nat) :=
  ∀ a b z, a ≤ b → b < z → z ≤ n → E a z → ∃ u, z ≤ u ∧ u ≤ n ∧ E b u

variable {n k a b z : Nat} {E : Step}

theorem endpoint (E : Step) (n a : Nat) :
    ∃ u, (u ≤ n ∧ Can E (min a n) u) ∧ ∀ v, v ≤ n → Can E (min a n) v → v ≤ u :=
  greatestNat ⟨_,Nat.min_le_right _ _,Or.inl rfl⟩

noncomputable def next (E : Step) (n a : Nat) := Classical.choose (endpoint E n a)

theorem longest (h : a ≤ n) :
    (next E n a ≤ n ∧ Can E a (next E n a)) ∧
      ∀ v, v ≤ n → Can E a v → v ≤ next E n a := by
  simpa only [next,Nat.min_eq_left h] using Classical.choose_spec (endpoint E n a)

theorem advance (h : a ≤ n) : a ≤ next E n a :=
  (longest h).2 a h (.inl rfl)

theorem extensionLaw : Extend E n ↔
    ∀ a b, a ≤ b → b ≤ n → next E n a ≤ next E n b := by
  constructor
  · intro e a b l h
    have s := longest (E:=E) (Nat.le_trans l h)
    by_cases le : next E n a ≤ b
    · exact Nat.le_trans le (advance h)
    have p : E a (next E n a) := s.1.2.elim (fun eq => by omega) And.right
    obtain ⟨u,z,f,r⟩ := e a b _ l (by omega) s.1.1 p
    exact Nat.le_trans z ((longest h).2 u f (.inr ⟨by omega,r⟩))
  · intro mono a b z l g h p
    have bn : b ≤ n := by omega
    have t := (longest (E:=E) (a:=a) (n:=n) (by omega)).2 z h (.inr ⟨by omega,p⟩)
    have le := mono a b l bn
    have s := (longest (E:=E) bn).1
    exact ⟨_,Nat.le_trans t le,s.1,s.2.elim (fun eq => by omega) And.right⟩

noncomputable def greedy (E : Step) (n : Nat) : Nat → Nat
  | 0 => 0
  | i+1 => next E n (greedy E n i)

theorem bounded (i : Nat) : greedy E n i ≤ n := by
  induction i with
  | zero => exact Nat.zero_le _
  | succ i ih => exact (longest ih).1.1

theorem later (h : a ≤ b) : greedy E n a ≤ greedy E n b := by
  induction h with
  | refl => exact Nat.le_refl _
  | step _ ih => exact Nat.le_trans ih (advance (bounded _))

theorem wins {c : Nat → Nat} (e : Extend E n) (h : Cuts n k c)
    (f : ∀ i, i < k → E (c i) (c (i+1))) : ∀ j, j ≤ k → c j ≤ greedy E n j := by
  intro j
  induction j with
  | zero => intro; rw [h.1]; exact Nat.zero_le _
  | succ i ih =>
    intro ik
    have t := ih (by omega)
    have l := h.2.2 i (i+1) (by omega) ik
    have u := h.2.2 (i+1) k ik (Nat.le_refl _)
    rw [h.2.1] at u
    exact Nat.le_trans ((longest (E:=E) (Nat.le_trans l u)).2 _ u
      (by by_cases a : c i = c (i+1); exact .inl a; exact .inr ⟨by omega,f i ik⟩)) (extensionLaw.mp e _ _ t (bounded _))

theorem stall (e : greedy E n (a+1) = greedy E n a) (le : a ≤ b) :
    greedy E n b = greedy E n a := by
  induction le with
  | refl => rfl
  | step i ih => rw [greedy,ih]; exact e

theorem optimal (e : Extend E n) (idle : E n n) :
    (∃ c, Cuts n k c ∧ ∀ i, i < k → E (c i) (c (i+1))) ↔ greedy E n k = n := by
  constructor
  · rintro ⟨c,h,f⟩
    have l := wins e h f k (Nat.le_refl _)
    rw [h.2.1] at l
    exact Nat.le_antisymm (bounded k) l
  · intro done
    refine ⟨greedy E n,⟨rfl,done,fun _ _ l _ => later l⟩,fun i l => ?_⟩
    have step : Can E (greedy E n i) (greedy E n (i+1)) :=
      (longest (E:=E) (bounded (E:=E) (n:=n) i)).1.2
    rcases step with eq|⟨_,v⟩
    · rw [← eq,← stall eq.symm (Nat.le_of_lt l),done]
      exact idle
    exact v

#print axioms extensionLaw
#print axioms optimal
end Resident
