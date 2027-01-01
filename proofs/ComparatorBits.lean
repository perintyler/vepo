import ComparatorFile
namespace Comparator
namespace Literal
variable {m n b k : Nat} {s : List Bool}

def choices : List Bool → Nat
  | [] => 0
  | h::t => (if h then 2^t.length else 0) + choices t

def emit : List Bool → List Bool
  | [] => []
  | h::t => (if h then zeroes (2^t.length) else []) ++ emit t

theorem emitted (u : List Bool) : emit u=zeroes (choices u) := by
  induction u with
  | nil => rfl
  | cons h t ih =>
    cases h <;> simp [emit,choices,ih,together]

theorem bound (u : List Bool) : choices u < 2^u.length := by
  induction u with
  | nil => decide
  | cons h t ih =>
    rw [choices,List.length_cons,Nat.pow_succ]
    split <;> omega

def encode : Nat → Nat → List Bool
  | 0,_ => []
  | b+1,n => decide (2^b≤n)::encode b (if 2^b≤n then n-2^b else n)

theorem sizeEncode (b n : Nat) : (encode b n).length=b := by
  induction b generalizing n with
  | zero => rfl
  | succ b ih => rw [encode,List.length_cons,ih]

theorem realize (p : n<2^b) : choices (encode b n)=n := by
  induction b generalizing n with
  | zero => simp [encode,choices];simp at p;omega
  | succ b ih =>
    rw [Nat.pow_succ] at p
    rw [encode,choices,sizeEncode]
    by_cases h : 2^b≤n
    · simp [h,ih (show n-2^b<2^b by omega)]
    simp [h,ih (Nat.lt_of_not_ge h)]

theorem unique (u : List Bool) : encode u.length (choices u)=u := by
  induction u with
  | nil => rfl
  | cons h t ih =>
    rw [List.length_cons,encode,choices]
    have p := bound t
    cases h
    · simp [Nat.not_le_of_gt p,ih]
    simp [ih]

theorem fullBits (b : Nat) : encode b (2^b-1)=List.replicate b true := by
  induction b with
  | zero => rfl
  | succ b ih =>
    rw [encode,Nat.pow_succ,List.replicate_succ]
    have := Nat.two_pow_pos b
    have p : 2^b≤2^b*2-1 := by omega
    simp [p,show 2^b*2-1-2^b=2^b-1 by omega,ih]

#print axioms emitted
#print axioms realize
#print axioms unique
#print axioms fullBits
end Literal
end Comparator
