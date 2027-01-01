import PrivateOptimum
namespace Envelope
namespace Scalar
open Copies Cells SignedFace Pricing
variable {m a i j k n x : Nat} {w : Word}

def domain (m x : Nat) := x ≤ m+1
def privateID (m i : Nat) := 0 < i ∧ i ≤ m
def A (m : Nat) := m+1
def B (m : Nat) := m+2
def avail (m x i : Nat) :=
  domain m x ∧ (i=A m ∨ i=B m ∨ privateID m i ∧ (x=0 ∨ x=i))
def fee (m a x i : Nat) :=
  if i=B m then (if x=0 then 2 else 0)
  else if i=a ∧ i≤m then 1 else (if x=0 then 0 else 2)
def data (m a : Nat) : Row := fun x i n => avail m x i ∧ n=fee m a x i

def zeros (w : Word) := w.count 0
def rest (w : Word) := (w.filter (· != 0)).length
def amount (m a : Nat) (w : Word) (i : Nat) :=
  if i=B m then 2*zeros w
  else if i=a ∧ i≤m then zeros w + rest w else 2*rest w

theorem cons (m a w i x) :
    amount m a (x::w) i = fee m a x i + amount m a w i := by
  by_cases h : x=0 <;> simp [amount,fee,h,zeros,rest] <;> split <;> grind

theorem sum : Sum (data m a) w i n ↔ (∀ x ∈ w, avail m x i) ∧ n = amount m a w i := by
  induction w generalizing n with
  | nil => simp [Sum,amount,zeros,rest]
  | cons x w ih =>
    rw [Sum,cons]
    simp only [data,ih,List.forall_mem_cons]
    grind

theorem cover (m a w i) (o : Over (domain m) w) (h : i=A m ∨ i=B m) :
    Sum (data m a) w i (amount m a w i) :=
  sum.mpr ⟨fun x y => ⟨o x y,by grind⟩,rfl⟩

def floor (w : Word) := min (2*zeros w) (2*rest w)

theorem minimum (m a i w) : floor w ≤ amount m a w i := by
  unfold floor amount
  split <;> grind

theorem commonCost (a : Nat) (o : Over (domain m) w) :
    ∃ i, Sum (data m a) w i (floor w) := by
  by_cases e : zeros w ≤ rest w
  · exact ⟨B m,by simpa [amount,floor,Nat.min_eq_left (Nat.mul_le_mul_left 2 e)] using cover m a w (B m) o (.inr rfl)⟩
  have z : amount m a w (A m) = floor w := by unfold amount A B floor;split <;> grind
  rw [← z];exact ⟨_,cover _ _ _ _ o (.inl rfl)⟩

theorem score (b : Best (data m a) w i n) : n = floor w := by
  obtain ⟨h,rfl⟩ := sum.mp b.1
  have o : Over (domain m) w := fun x y => (h x y).1
  obtain ⟨d,t⟩ := commonCost a o
  have := b.2 _ _ t
  have := minimum m a i w
  unfold Before at *
  omega

#print axioms score
end Scalar
end Envelope
