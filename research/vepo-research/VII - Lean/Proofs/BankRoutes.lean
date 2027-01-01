import ProbeBank
namespace Envelope
namespace FixedProbe
variable {I : Nat → Prop} {H : Row} {B K c x n : Nat} {b : Bool}
  {u v : Word}

theorem spine (h : Bound I H B) {j : Nat} (l : j ≤ K) :
    Path (bank I B K) H (B+j) c n ↔ B ≤ c ∧ c+n=B+j := by
  induction j generalizing n with
  | zero =>
    rw [branch (apart h) (.inl (by omega))]
    simp [bank]
    omega
  | succ j ih =>
    rw [branch (apart h) (.inl (by omega))]
    have pp : (bank I B K).parents (B+(j+1)) = [B+j] := by
      simp [bank,show B+j+1 ≠ B by omega,show B+j+1 ≤ B+K by omega,← Nat.add_assoc]
    rw [pp]
    simp only [List.mem_singleton,exists_eq_left,ih (by omega)]
    constructor
    · rintro (t|⟨k,p,r⟩) <;> omega
    · intro g
      by_cases z : n=0
      · left; omega
      exact .inr ⟨n-1,by omega,by omega⟩

theorem route (h : Bound I H B) (ix : I x) :
    Path (bank I B K) H (port B K b x) c n ↔
    (c=port B K b x ∧ n=0) ∨ (B ≤ c ∧ c ≤ B+extra K b ∧ c+n=B+extra K b+1) ∨
    ∃ m, H x c m ∧ n=m+1 := by
  rw [branch (apart h) (.inr ⟨b,x,ix,rfl⟩),entry]
  apply or_congr_right
  have l : extra K b ≤ K := by cases b <;> simp [extra]
  simp only [List.mem_cons,List.not_mem_nil,or_false]
  constructor
  · rintro ⟨_,rfl|rfl,k,p,rfl⟩
    · exact .inr ⟨k,(fromOld (apart h) ix).mp p,rfl⟩
    · have := (spine h l).mp p
      left; omega
  · rintro (u|⟨k,p,rfl⟩)
    · exact ⟨_,.inr rfl,n-1,(spine h l).mpr (by omega),by omega⟩
    · exact ⟨_,.inl rfl,k,.old p,rfl⟩

theorem old (h : Bound I H B) (o : Over I u) (l : c < B) :
    Sum (Path (bank I B K) H) (u.map (port B K b)) c n ↔
      ∃ m, Sum H u c m ∧ n=u.length+m := by
  induction u generalizing n with
  | nil => simp [Sum]
  | cons x u ih =>
    have ix := o x (by simp)
    have t : Over I u := fun i h => o i (by simp [h])
    have ne : c ≠ port B K b x := by unfold port; omega
    simp only [List.map_cons,Sum,route h ix,ih t,ne,show ¬ B ≤ c by omega,false_and,
      false_or,List.length_cons]
    constructor
    · rintro ⟨_,_,⟨a,p,rfl⟩,⟨m,q,rfl⟩,rfl⟩
      exact ⟨_,⟨a,m,p,q,rfl⟩,by omega⟩
    · rintro ⟨_,⟨a,m,p,q,rfl⟩,rfl⟩
      exact ⟨_,_,⟨a,p,rfl⟩,⟨m,q,rfl⟩,by omega⟩

theorem root (h : Bound I H B) (o : Over I u) :
    Sum (Path (bank I B K) H) (u.map (port B K b)) B n ↔
      n = u.length + extra K b*u.length := by
  induction u generalizing n with
  | nil => simp [Sum]
  | cons x u ih =>
    have ix := o x (by simp)
    have t : Over I u := fun i h => o i (by simp [h])
    have ne : B ≠ port B K b x := by unfold port; omega
    have imp (m : Nat) : ¬ H x B m := fun p => Nat.lt_irrefl _ (h.row _ _ _ p).2
    simp only [List.map_cons,Sum,route h ix,ih t,ne,imp,false_and,false_or,
      List.length_cons,Nat.mul_succ]
    constructor
    · rintro ⟨a,m,p,q,rfl⟩
      rcases p with ⟨_,_,e⟩|⟨_,bad⟩
      · omega
      · exact bad.elim
    · intro p
      exact ⟨extra K b+1,_,.inl (by omega),rfl,by omega⟩

#print axioms route
#print axioms old
#print axioms root
end FixedProbe
end Envelope
