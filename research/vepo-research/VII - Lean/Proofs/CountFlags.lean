import CountAlphabet
namespace Counts
namespace Alphabet
variable {α : Type} {xs : List α} {cs ds : Formula α} {p q : Rule α}

def count (b : α → Bool) (n : Nat) : Rule α := ⟨fun a => if b a then 1 else 0,n⟩
def forbid (b : α → Bool) : Rule α := ⟨fun a => if b a then -1 else 0,0⟩

theorem countLaw (b : α → Bool) (n : Nat) :
    met xs (count b n) ↔ n≤(xs.filter b).length := by
  have e : (xs.map (count b n).coeff).sum=((xs.filter b).length : Int) := by
    induction xs with
    | nil => simp
    | cons x xs ih =>
      rw [List.map_cons,List.sum_cons,ih]
      by_cases m : b x=true <;> simp [m,count] <;> omega
  rw [met,e]
  simp [count]

theorem requireLaw (b : α → Bool) :
    met xs (count b 1) ↔ ∃ t∈xs, b t := by
  rw [countLaw]
  change 0<(xs.filter b).length ↔ _
  simp [List.length_pos_iff_exists_mem]

theorem forbidLaw (b : α → Bool) :
    met xs (forbid b) ↔ ¬∃ t∈xs, b t := by
  have e : (xs.map (forbid b).coeff).sum= -((xs.filter b).length : Int) := by
    induction xs with
    | nil => simp
    | cons x xs ih =>
      rw [List.map_cons,List.sum_cons,ih]
      by_cases m : b x=true <;> simp [m,forbid] <;> omega
  rw [← requireLaw,countLaw,met,e]
  simp [forbid]

theorem both : accepts xs (cs++ds) ↔ accepts xs cs ∧ accepts xs ds := by
  simp [accepts,or_imp,forall_and]

theorem one : accepts xs [[p]] ↔ met xs p := by simp [accepts]

theorem eitherRule : accepts xs [[p,q]] ↔ met xs p ∨ met xs q := by
  simp [accepts,or_and_right,exists_or]

theorem each {β : Type} (f : β → System α) (ids : List β) :
    accepts xs (ids.map f) ↔ ∀ i∈ids, accepts xs [f i] := by simp [accepts]

#print axioms forbidLaw
end Alphabet
end Counts
