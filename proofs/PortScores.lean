import BankRoutes
namespace Envelope
namespace FixedProbe
variable {I : Nat → Prop} {H : Row} {B K c n : Nat} {u v : Word}

def mix (B K : Nat) (u v : Word) :=
  u.map (port B K true) ++ v.map (port B K false)

theorem low (h : Bound I H B) (p : Over I u) (q : Over I v)
    (a : 0 < u.length) (b : 0 < v.length)
    (s : Sum (Path (bank I B K) H) (mix B K u v) c n) : c ≤ B := by
  obtain ⟨i,j,x,y,_⟩ := add.mp s
  cases u with
  | nil => simp at a
  | cons z zs =>
    cases v with
    | nil => simp at b
    | cons w ws =>
      obtain ⟨_,_,l,_⟩ := x
      obtain ⟨_,_,r,_⟩ := y
      have left := (route h (p z (by simp))).mp l
      have right := (route h (q w (by simp))).mp r
      simp [extra,port] at left right
      rcases left with l|l|⟨i,d,_⟩
      · rcases right with r|r|⟨j,d,_⟩
        · omega
        · omega
        · exact Nat.le_of_lt (h.row _ _ _ d).2
      · rcases right with r|r|⟨j,d,_⟩
        · omega
        · omega
        · exact Nat.le_of_lt (h.row _ _ _ d).2
      · exact Nat.le_of_lt (h.row _ _ _ d).2

theorem mixed (h : Bound I H B) (p : Over I u) (q : Over I v)
    (a : 0 < u.length) (b : 0 < v.length) :
    Sum (Path (bank I B K) H) (mix B K u v) c n ↔
    (c=B ∧ n=(u++v).length+K*u.length) ∨
    (c<B ∧ ∃ m, Sum H (u++v) c m ∧ n=(u++v).length+m) := by
  constructor
  · intro s
    have := low h p q a b s
    obtain ⟨i,j,x,y,rfl⟩ := add.mp s
    by_cases eq : c=B
    · subst c
      rw [root h p] at x
      rw [root h q] at y
      left
      simp [extra] at x y
      simp [x,y]; omega
    have l : c < B := by omega
    obtain ⟨g,u',rfl⟩ := (old h p l).mp x
    obtain ⟨t,v',rfl⟩ := (old h q l).mp y
    exact .inr ⟨l,_,add.mpr ⟨g,t,u',v',rfl⟩,by rw [List.length_append];omega⟩
  · rintro (⟨rfl,rfl⟩|⟨l,m,s,rfl⟩)
    · exact add.mpr ⟨_,_,(root h p).mpr rfl,(root h q).mpr rfl,by
        simp [extra];omega⟩
    obtain ⟨g,t,u',v',rfl⟩ := add.mp s
    exact add.mpr ⟨_,_,(old h p l).mpr ⟨g,u',rfl⟩,(old h q l).mpr ⟨t,v',rfl⟩,
      by rw [List.length_append];omega⟩

#print axioms mixed
end FixedProbe
end Envelope
