import Carry
namespace Atlas
namespace Tokens
abbrev Desc (xs : List Nat) := xs.Pairwise (· > ·)

theorem flip (xs : List Nat) : eval xs.reverse=eval xs := by
  have snoc (i) (ys : List Nat) : eval (ys++[i])=2^i+eval ys := by
    induction ys with
    | nil => rfl
    | cons j ys ih => rw [List.cons_append,eval,eval,ih]; omega
  induction xs with
  | nil => rfl
  | cons x xs ih => rw [List.reverse_cons,snoc,ih,eval]

theorem bound {xs : List Nat} (s : Desc xs) (n : Nat) (b : ∀ i∈xs, i<n) :
    eval xs < 2^n := by
  induction xs generalizing n with
  | nil => exact Nat.pow_pos (by decide)
  | cons j xs ih =>
    obtain ⟨l,h⟩ := List.pairwise_cons.mp s
    have e := ih h j (fun i m => l i m)
    have p : 2^(j+1)≤2^n := Nat.pow_le_pow_right (by decide) (b j (by simp))
    rw [Nat.pow_succ] at p
    rw [eval]
    omega

def smaller : List Nat → List Nat → Bool
  | [],[] => false
  | [],_::_ => true
  | _::_,[] => false
  | i::xs,j::ys => if i=j then smaller xs ys else decide (i<j)

theorem lex {xs ys : List Nat} (s : Desc xs) (t : Desc ys) :
    smaller xs ys=true ↔ eval xs<eval ys := by
  induction xs generalizing ys with
  | nil =>
    cases ys with
    | nil => decide
    | cons j ys =>
      have : 0<2^j := Nat.pow_pos (by decide)
      simp [smaller,eval]; omega
  | cons i xs ih =>
    cases ys with
    | nil => simp [smaller,eval]
    | cons j ys =>
      obtain ⟨a,b⟩ := List.pairwise_cons.mp s
      obtain ⟨c,d⟩ := List.pairwise_cons.mp t
      by_cases e : i=j
      · subst j; simp [smaller,eval,ih b d]
      simp only [smaller,e,↓reduceIte,decide_eq_true_eq]
      constructor
      · intro h
        have p := bound s j (List.forall_mem_cons.mpr
          ⟨h,fun r m => Nat.lt_trans (a r m) h⟩)
        change eval (i::xs) < 2^j+eval ys
        omega
      · intro h
        apply Classical.byContradiction
        intro no
        have p := bound t i (List.forall_mem_cons.mpr
          ⟨by omega,fun r m => Nat.lt_trans (c r m) (by omega)⟩)
        change 2^i+eval xs < eval (j::ys) at h
        omega

def encode (xs : List Nat) := (normal xs).reverse
theorem compareLaw (xs ys : List Nat) :
    smaller (encode xs) (encode ys)=true ↔ eval xs<eval ys := by
  have h (zs : List Nat) : Desc (encode zs) := List.pairwise_reverse.mpr (carry zs).1
  rw [lex (h xs) (h ys)]
  simp only [encode,flip,(carry xs).2.1,(carry ys).2.1]

def powers {n : Nat} (cs : List (Cube n)) := cs.map (fun c => n-literals c)
theorem represents {n : Nat} (cs : List (Cube n)) : eval (powers cs)=mass cs := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    change 2^(n-literals c)+eval (powers cs)=_
    rw [ih]
    simp [mass,weight]

def compressed : {n : Nat} → List (Cube n) → Point n
  | 0,_ => unit
  | _+1,cs =>
    let b := smaller (encode (powers (prune true cs))) (encode (powers (prune false cs)))
    put b (compressed (prune b cs))

theorem sameSearch {n : Nat} (cs : List (Cube n)) : compressed cs=greedy cs := by
  induction n with
  | zero => rfl
  | succ n ih =>
    have e (l r : List (Cube n)) :
        smaller (encode (powers l)) (encode (powers r))=decide (mass l<mass r) := by
      apply Bool.eq_iff_iff.mpr
      rw [compareLaw,represents,represents,decide_eq_true_eq]
    rw [compressed,greedy]
    dsimp only
    rw [e,ih]

#print axioms compareLaw
#print axioms sameSearch
end Tokens
end Atlas
