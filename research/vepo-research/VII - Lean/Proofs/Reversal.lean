import Catalog
namespace Occupancy
namespace Check

theorem separating : Separates 8 3 ∧ Separates 8 4 ∧ Separates 8 6 := by
  exact ⟨sound (by decide +kernel),sound (by decide +kernel),sound (by decide +kernel)⟩

def left : Row
  | 1 => 1
  | 2 => 2
  | 3 => 1
  | _ => 0

def right : Row
  | 1 => 4
  | 4 => 1
  | _ => 0

theorem witnesses : Valid 8 8 left ∧ Valid 8 8 right ∧
    forecast 8 8 left 5=95588 ∧ forecast 8 8 right 5=95588 ∧ ¬Same 8 left right := by
  refine ⟨⟨?_,by decide +kernel⟩,⟨?_,by decide +kernel⟩,
    by decide +kernel,by decide +kernel,fun h => ?_⟩
  · intro i _; unfold left; split <;> decide
  · intro i _; unfold right; split <;> decide
  · have v := h 1 (by decide) (by decide)
    contradiction

theorem reversal : Separates 8 4 ∧ ¬Separates 8 5 ∧ Separates 8 6 := by
  obtain ⟨a,b,e,h,d⟩ := witnesses
  exact ⟨separating.2.1,fun t => d (t _ _ a b (e.trans h.symm)),separating.2.2⟩

#print axioms reversal
end Check
end Occupancy
