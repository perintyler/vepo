import FixedCover
namespace FixedGrid
open PairBound Classical
variable {n g d : Nat} {T : Tests n g d} {i j : Fin g}

theorem dichotomy (h : Supply T) (budget : n<d+d) (ne : i≠j) (x : Fin d)
    (miss : ∀ r, T r (i,x) → ¬Omit T j r) (r : Fin n) :
    (∃ z, z≠x ∧ Solo T i r z) ∨ (T r (i,x) ∧ ∃ z, Solo T j r z) := by
  apply Classical.byContradiction
  intro bad
  obtain ⟨s,p⟩ := forced h ne x miss
  let t (y : Fin d) := if y=x then r else choose (privateRow h i y)
  have m (y) (a : y≠x) : Solo T i (t y) y := by
    simp only [t,ite_eq_right a]
    exact choose_spec (privateRow h i y)
  have dif (y) (a : y≠x) : t y≠r := by
    intro e
    exact bad (.inl ⟨y,a,e ▸ m y a⟩)
  apply Nat.not_le_of_lt budget
  apply twice (s:=s) (t:=t) (distinct (T:=T) (i:=j) (fun y => (p y).2))
  · intro y z e
    by_cases a : y=x
    · subst y
      by_cases b : z=x
      · exact b.symm
      exact False.elim (dif z b (by simpa [t] using e.symm))
    by_cases b : z=x
    · subst z
      exact False.elim (dif y a (by simpa [t] using e))
    exact (m z b).2 y (e ▸ (m y a).1)
  · intro y z e
    by_cases a : z=x
    · subst z
      have w : s y=r := by simpa [t] using e
      exact bad (.inr ⟨w ▸ (p y).1,y,w ▸ (p y).2⟩)
    exact a ((m z a).2 x (e ▸ (p y).1)).symm

theorem populated (h : Supply T) (budget : n<d+d) (ne : i≠j) (x : Fin d)
    (miss : ∀ r, T r (i,x) → ¬Omit T j r) (r : Fin n) : ∃ z, T r (i,z) := by
  rcases dichotomy h budget ne x miss r with ⟨z,_,s⟩|⟨m,_⟩
  · exact ⟨z,s.1⟩
  · exact ⟨x,m⟩

theorem avoids (h : Supply T) (budget : n<d+d) (size : 2≤d)
    (ne : i≠j) (x : Fin d) : ∃ r, T r (i,x) ∧ Omit T j r := by
  apply Classical.byContradiction
  intro bad
  have m := populated h budget ne x (fun r a b => bad ⟨r,a,b⟩)
  have left (y : Fin d) (r) (_ : T r (j,y)) : ¬Omit T i r := by
    obtain ⟨z,a⟩ := m r
    exact fun e => e z a
  have right (y : Fin d) (r) (_ : T r (i,y)) : ¬Omit T j r := by
    obtain ⟨z,a⟩ := populated h budget ne.symm x (left x) r
    exact fun e => e z a
  have single (r) : ∃ z, Solo T j r z := by
    obtain ⟨y,a⟩ := m r
    rcases dichotomy h budget ne y (right y) r with ⟨z,b,c⟩|⟨_,s⟩
    · exact False.elim (b (c.2 y a).symm)
    · exact s
  obtain ⟨s,f⟩ := forced h ne.symm ⟨0,by omega⟩ (left _)
  obtain ⟨t,q⟩ := forced h ne.symm ⟨1,by omega⟩ (left _)
  apply Nat.not_le_of_lt budget
  refine twice (s:=s) (t:=t) (distinct (T:=T) (i:=i) (fun y => (f y).2))
    (distinct (T:=T) (i:=i) (fun y => (q y).2)) ?_
  intro y z e
  obtain ⟨w,_,uniq⟩ := single (t z)
  have l : (⟨0,by omega⟩ : Fin d)=w := uniq _ (e ▸ (f y).1)
  have v := uniq _ (q z).1
  have eq := congrArg Fin.val (l.trans v.symm)
  contradiction
#print axioms avoids
end FixedGrid
