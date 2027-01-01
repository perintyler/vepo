import ComparatorPrices
namespace Comparator
namespace Literal
variable {m n b k : Nat} {s : List Bool}

def zeroes (n : Nat) := List.replicate n false
def clean (m : Nat) (s : List Bool) := ¬ (zeroes m <:+: s)

theorem together (m n : Nat) : zeroes m ++ zeroes n=zeroes (m+n) := by
  induction m with
  | zero => simp [zeroes]
  | succ m ih =>
    rw [Nat.succ_add]
    unfold zeroes at *
    rw [List.replicate_succ,List.cons_append,ih,List.replicate_succ]

theorem start (m n : Nat) (s : List Bool) :
    (zeroes m <+: zeroes n ++ true::s) ↔ m≤n := by
  induction n generalizing m with
  | zero =>
    cases m with
    | zero => simp [zeroes]
    | succ m => simp [zeroes,List.replicate_succ,List.prefix_iff_eq_take]
  | succ n ih =>
    cases m with
    | zero => simp [zeroes]
    | succ m =>
      unfold zeroes at *
      rw [List.replicate_succ,List.replicate_succ,List.cons_append,List.prefix_cons_inj,ih]
      omega

theorem separate (m n : Nat) (s : List Bool) :
    clean (m+1) (zeroes n ++ true::s) ↔ n<m+1 ∧ clean (m+1) s := by
  induction n with
  | zero =>
    change (¬(zeroes (m+1) <:+: true::s)) ↔ _
    rw [List.infix_cons_iff]
    have d := start (m+1) 0 s
    change (zeroes (m+1) <+: true::s) ↔ _ at d
    simp [d,clean]
  | succ n ih =>
    have h := start (m+1) (n+1) s
    rw [show zeroes (n+1)=false::zeroes n from List.replicate_succ,List.cons_append] at h ⊢
    unfold clean at *
    rw [List.infix_cons_iff,h,not_or,ih]
    exact ⟨fun v => ⟨Nat.lt_of_not_ge v.1,v.2.2⟩,
      fun v => ⟨Nat.not_le_of_lt v.1,by omega,v.2⟩⟩

theorem last (m n : Nat) : clean (m+1) (zeroes n) ↔ n<m+1 := by
  constructor
  · intro h
    apply Nat.lt_of_not_ge
    intro z
    apply h
    exact List.IsPrefix.isInfix ⟨zeroes (n-(m+1)),by rw [together,Nat.add_sub_of_le z]⟩
  intro h p
  have := p.length_le
  simp [zeroes] at this
  omega

theorem wrongGap :
    clean 2 (zeroes 1 ++ true::zeroes 1) ∧ ¬clean 2 (zeroes 1 ++ zeroes 1) := by
  rw [separate,last,together,last]
  decide

#print axioms separate
#print axioms wrongGap
end Literal
end Comparator
