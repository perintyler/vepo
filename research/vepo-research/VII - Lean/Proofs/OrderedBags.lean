import Std
namespace Resident

theorem leastNat {P : Nat → Prop} {n : Nat} (h : P n) :
    ∃ m, P m ∧ ∀ i, P i → m ≤ i := by
  induction n using Nat.strongRecOn with
  | ind n ih =>
    by_cases a : ∃ i, i < n ∧ P i
    · obtain ⟨i,l,p⟩ := a
      exact ih i l p
    exact ⟨n,h,fun i p => Nat.le_of_not_gt (fun l => a ⟨i,l,p⟩)⟩

theorem greatestNat {P : Nat → Prop} {n : Nat} (h : ∃ i, i ≤ n ∧ P i) :
    ∃ m, (m ≤ n ∧ P m) ∧ ∀ i, i ≤ n → P i → i ≤ m := by
  obtain ⟨i,l,p⟩ := h
  let Q := fun j => j ≤ n ∧ P (n-j)
  obtain ⟨j,⟨a,b⟩,minj⟩ := leastNat (P:=Q) (n:=n-i) ⟨by omega,by rwa [show n-(n-i)=i by omega]⟩
  refine ⟨n-j,⟨by omega,b⟩,fun z le hz => ?_⟩
  have := minj (n-z) ⟨by omega,by rwa [show n-(n-z)=z by omega]⟩
  omega

variable {Q R : Type}

abbrev Bag (R : Type) := R → Prop
def Closed (fit : Bag R → Prop) := ∀ x y, (∀ r, x r → y r) → fit y → fit x
def Convex (k : Nat) (B : Nat → Bag R) := ∀ i j l, i ≤ j → j ≤ l → l < k →
  ∀ r, B i r → B l r → B j r
def Order (D : Q → Q → Prop) :=
  (∀ q, D q q) ∧ ∀ p q u, D p q → D q u → D p u
def Places (D : Q → Q → Prop) (A : Q → Bag R) (k : Nat) (B : Nat → Bag R) :=
  ∃ t : Q → Nat, (∀ q, t q < k) ∧ (∀ p q, D p q → t p ≤ t q) ∧
    ∀ q r, A q r → B (t q) r

/-- Include diagonal edges. The first conjunct supplies a time even for an empty proof. -/
def Pairs (D : Q → Q → Prop) (A : Q → Bag R) (k : Nat) (B : Nat → Bag R) :=
  (∀ _ : Q, 0 < k) ∧ ∀ p q, D p q → ∀ r s, A p r → A q s →
    ∃ i j, i ≤ j ∧ j < k ∧ B i r ∧ B j s

def Ready (D : Q → Q → Prop) (A : Q → Bag R) (B : Nat → Bag R) (q : Q) (t : Nat) :=
  ∀ p, D p q → ∀ r, A p r → ∃ i, i ≤ t ∧ B i r

variable {D : Q → Q → Prop} {A : Q → Bag R} {k : Nat} {B : Nat → Bag R}

theorem earliest (ord : Order D) (c : Convex k B) (h : Pairs D A k B) :
    ∃ t : Q → Nat, (∀ q, t q < k) ∧ (∀ p q, D p q → t p ≤ t q) ∧
      (∀ q r, A q r → B (t q) r) ∧ ∀ q u, Ready D A B q u → t q ≤ u := by
  have ex (q : Q) : ∃ m, Ready D A B q m ∧ ∀ u, Ready D A B q u → m ≤ u := by
    apply leastNat (n:=k-1)
    intro p _ r a
    obtain ⟨i,j,l,g,y,_⟩ := h.2 p p (ord.1 p) r r a a
    exact ⟨i,by omega,y⟩
  let t q := Classical.choose (ex q)
  have past (q : Q) : Ready D A B q (t q) := (Classical.choose_spec (ex q)).1
  have fst (q : Q) : ∀ u, Ready D A B q u → t q ≤ u := (Classical.choose_spec (ex q)).2
  have bound (q : Q) : t q < k := by
    have le := fst q (k-1) (by
      intro p _ r a
      obtain ⟨i,j,l,g,y,_⟩ := h.2 p p (ord.1 p) r r a a
      exact ⟨i,by omega,y⟩)
    have := h.1 q
    omega
  refine ⟨t,bound,fun p q d => fst p (t q) (fun u e => past q u (ord.2 u p q e d)),?_,fst⟩
  intro q s a
  obtain ⟨i,l,y⟩ := past q q (ord.1 q) s a
  by_cases eq : i = t q
  · rwa [← eq]
  apply Classical.byContradiction
  intro miss
  have smaller := fst q (t q-1) (by
    intro p d r b
    obtain ⟨u,v,uv,vk,x,z⟩ := h.2 p q d r s b a
    have lt : v < t q := Nat.lt_of_not_ge (fun ge => miss (c i (t q) v l ge vk s y z))
    exact ⟨u,by omega,x⟩)
  omega

theorem pairLaw (ord : Order D) (c : Convex k B) :
    Places D A k B ↔ Pairs D A k B := by
  constructor
  · rintro ⟨t,b,o,a⟩
    exact ⟨fun q => Nat.zero_lt_of_lt (b q),fun p q d r s u v =>
      ⟨t p,t q,o p q d,b q,a p r u,a q s v⟩⟩
  · intro h
    obtain ⟨t,b,o,a,_⟩ := earliest ord c h
    exact ⟨t,b,o,a⟩

#print axioms earliest
#print axioms pairLaw
end Resident
