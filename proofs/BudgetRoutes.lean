import BudgetRails
namespace Envelope
namespace HistoryCaps
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {B d k m i j n a b c x y z t : Nat}

variable {D : Nat → Nat} {b' : Bool}

theorem stepRail (p : j+1≤k) :
    (rails I B k a D).parents (rail B b' (j+1)) = [rail B b' j] := by
  have t := (railRange (B:=B) (b':=b') p).2
  have r : rail B b' (j+1) ≠ B := by cases b' <;> simp [rail] <;> omega
  simp only [rails,ite_eq_right r,ite_eq_left t,List.cons.injEq,and_true]
  cases b' <;> simp [rail] <;> split <;> split <;> omega

theorem onRail (h : Bound I H B) (p : j≤k) :
    Path (rails I B k a D) H (rail B b' j) c n ↔
      ∃ t, t+n=j ∧ c=rail B b' t := by
  induction j generalizing n with
  | zero =>
    rw [branch (apartRails h) (.inl (railRange p))]
    simp [rail,rails,and_assoc,and_comm]
  | succ j ih =>
    rw [branch (apartRails h) (.inl (railRange p)),stepRail p]
    simp only [List.mem_singleton,exists_eq_left,ih (by omega)]
    constructor
    · rintro (⟨rfl,rfl⟩|⟨l,⟨t,e,rfl⟩,rfl⟩)
      · exact ⟨_,rfl,rfl⟩
      exact ⟨t,by omega,rfl⟩
    rintro ⟨t,e,rfl⟩
    cases n with
    | zero => exact .inl ⟨by rw [Nat.add_zero] at e;rw [e],rfl⟩
    | succ n => exact .inr ⟨n,⟨t,by omega,rfl⟩,rfl⟩

theorem fromTip (h : Bound I H B) (ix : I x) :
    Path (rails I B k a D) H (tip B k x) c n ↔
      (c=tip B k x ∧ n=0) ∨ (∃ t,H x c t ∧ n=t+1) ∨
      ∃ t, t+n=min k (D x)+1 ∧ t≤min k (D x) ∧ c=rail B (decide (x=a)) t := by
  rw [branch (apartRails h) (.inr ⟨x,ix,rfl⟩),tipParents]
  simp only [List.mem_cons,List.not_mem_nil,or_false,or_and_right,exists_or,
    exists_eq_left,fromOld (apartRails h) ix,onRail h (Nat.min_le_left k (D x))]
  apply or_congr_right
  apply or_congr_right
  constructor
  · rintro ⟨l,⟨t,e,rfl⟩,rfl⟩
    exact ⟨t,by omega,by omega,rfl⟩
  rintro ⟨t,e,u,rfl⟩
  exact ⟨n-1,⟨t,by omega,rfl⟩,by omega⟩

#print axioms onRail
#print axioms fromTip
end HistoryCaps
end Envelope
