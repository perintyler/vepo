import Omissions
namespace FixedGrid
open PairBound Classical
variable {n g d : Nat} {T : Tests n g d}

noncomputable def reserve (h : Supply T) (i : Fin g) (x : Fin d) :=
  choose (privateRow h i x)

theorem solo (h : Supply T) (i : Fin g) (x : Fin d) : Solo T i (reserve h i x) x :=
  choose_spec (privateRow h i x)

def Reserved (h : Supply T) (i : Fin g) (r : Fin n) := ∃ x, reserve h i x=r
def Extra (h : Supply T) (i : Fin g) (r : Fin n) := ¬ Omit T i r ∧ ¬Reserved h i r

theorem reserveSize (h : Supply T) (i : Fin g) :
    number (List.finRange n) (Reserved h i) = d := by
  have nd : ((List.finRange d).map (reserve h i)).Nodup :=
    List.Pairwise.map _ (fun _ _ ne e => ne (distinct (solo h i) e)) (List.nodup_finRange _)
  have e : ((List.finRange n).filter fun r => decide (Reserved h i r)).Perm
      ((List.finRange d).map (reserve h i)) := by
    rw [List.perm_ext_iff_of_nodup ((List.nodup_finRange _).filter _) nd]
    simp [List.mem_finRange]; intro; rfl
  simpa [number] using e.length_eq

theorem reservedActive (h : Supply T) (i : Fin g) (r : Fin n) :
    Reserved h i r → ¬Omit T i r := by
  rintro ⟨x,rfl⟩ a
  exact a x (solo h i x).1

theorem splitCount (h : Supply T) (i : Fin g) (xs : List (Fin n)) :
    number xs (Omit T i)+number xs (Extra h i)+number xs (Reserved h i)=xs.length := by
  induction xs with
  | nil => rfl
  | cons r xs ih =>
    have t := reservedActive h i r
    by_cases a : Omit T i r <;> by_cases b : Reserved h i r <;>
      simp [number,Extra,a,b] at * <;> omega

theorem cross (h : Supply T) (budget : n<d+d) (size : 2≤d) :
    Cross (List.finRange n) (List.finRange g) (Omit T) (Extra h) := by
  intro i _ j _ ne
  apply Classical.byContradiction
  intro bad
  apply Nat.not_le_of_lt budget
  refine twice (s:=reserve h i) (t:=reserve h j) (distinct (solo h i)) (distinct (solo h j)) ?_
  intro x y e
  obtain ⟨r,m,a⟩ := avoids h budget size ne.symm y
  have z : Reserved h j r := by
    apply Classical.byContradiction
    intro b
    exact bad ⟨r,List.mem_finRange _,a,(fun c => c y m),b⟩
  obtain ⟨v,rfl⟩ := z
  have f := (solo h j v).2 _ m
  subst v
  exact a x (e ▸ (solo h i x).1)

theorem upper {g d n} (m : 0<g) (size : 2≤d) (budget : n<d+d)
    (p : Feasible g d n) : d≤n ∧ g≤mid (n-d) := by
  obtain ⟨T,t⟩ := p
  have h := sufficesOnly.mp t
  have parts (i : Fin g) := splitCount h i (List.finRange n)
  simp only [reserveSize,List.length_finRange] at parts
  have := parts ⟨0,m⟩
  refine ⟨by omega,?_⟩
  have a := bollobas (q:=n-d) (List.nodup_finRange n) (List.nodup_finRange g)
    (cross h budget size) (fun _ _ _ _ omission p => p.1 omission)
    (fun i _ => by have := parts i; omega)
  simpa using a

#print axioms upper
end FixedGrid
