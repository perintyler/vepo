import Walks
namespace Envelope
namespace Walks
namespace Older

/-- The 6→2 shortcut is common to all graphs. Vary the other branch.
    Input 7 is a child of 1. Input 8 is a child of the join 6. -/
def ps (tip : Nat) : Parents
  | 0 => []
  | 1 => [0]
  | 2 => [0]
  | 3 => [1]
  | 4 => [3]
  | 5 => [4]
  | 6 => [2,tip]
  | 7 => [1]
  | 8 => [6]
  | _ => []

def J (tip : Nat) := graph 9 (ps tip)
def Good (t : Nat) := t=1 ∨ t=4 ∨ t=5

variable {t c n : Nat}

theorem order (g : Good t) : Ordered 9 (ps t) := by
  intro x l y q
  have h : x=0 ∨ x=1 ∨ x=2 ∨ x=3 ∨ x=4 ∨ x=5 ∨ x=6 ∨ x=7 ∨ x=8 := by omega
  unfold Good at g
  rcases h with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> simp [ps] at q <;> omega

theorem pair (g : Good t) :
    Sum (J t) [7,8] c n ↔ (c,n) ∈ pairs 9 (ps t) 7 8 :=
  (exactPairs (order g) (by decide) (by decide)).symm

theorem table (g : Good t) :
    Sum (J t) [7,8] c n ↔ (c=0 ∧ (n=5 ∨ n=(if t=1 then 5 else t+3))) ∨
      (c=1 ∧ n=(if t=1 then 3 else t+1)) := by
  rw [pair g]
  rcases g with rfl|rfl|rfl <;>
    simp [pairs,walks,ps,List.flatMap_cons,List.filterMap_cons] <;> grind

theorem raw (g : Good t) : maxima (J t) [7,8] = [7,8] := by
  have a : ¬ Reach (J t) 7 8 := by
    rintro ⟨m,h⟩
    have := (exactWalk (c:=8) (fuel:=9) (x:=7) (order g) (by decide) (by decide)).mpr h
    simp [walks,ps] at this
  have b : ¬ Reach (J t) 8 7 := by
    rintro ⟨m,h⟩
    have := (exactWalk (c:=7) (fuel:=9) (x:=8) (order g) (by decide) (by decide)).mpr h
    rcases g with rfl|rfl|rfl <;> simp [walks,ps] at this
  unfold maxima
  rw [show [7,8].eraseDups = [7,8] by decide]
  simp [a,b]

def Lowest (H : Row) (w : Word) (d : Nat) :=
  (∃ k, Sum H w d k) ∧ ∀ i k, Sum H w i k → Reach H i d → i=d

theorem lowest (g : Good t) : Lowest (J t) [7,8] c ↔ c=1 := by
  have a : Reach (J t) 1 0 :=
    ⟨1,Path.step (y:=0) (by decide : 1 < 9) (by simp [dag,ps])
      (Path.self (by decide : 0 < 9))⟩
  have b : ¬ Reach (J t) 0 1 := by
    rintro ⟨m,h⟩
    have := (exactWalk (c:=1) (fuel:=9) (x:=0) (order g) (by decide) (by decide)).mpr h
    simp [walks,ps] at this
  have one : Sum (J t) [7,8] 1 (if t=1 then 3 else t+1) := (table g).mpr (by simp)
  constructor
  · rintro ⟨⟨j,s⟩,z⟩
    rcases (table g).mp s with ⟨rfl,_⟩|h
    · exact (z 1 _ one a).symm
    · exact h.1
  · rintro rfl
    refine ⟨⟨_,one⟩,fun i k s e => ?_⟩
    rcases (table g).mp s with ⟨rfl,_⟩|h
    · contradiction
    · exact h.1

theorem strict : Best (J 1) [7,8] 1 3 ∧ Best (J 5) [7,8] 0 5 ∧
    (∀ m, Sum (J 1) [7,8] 0 m → 3 < m) ∧ (∀ m, Sum (J 5) [7,8] 1 m → 5 < m) := by
  have a : Good 1 := Or.inl rfl
  have b : Good 5 := Or.inr (Or.inr rfl)
  refine ⟨⟨(table a).mpr (by decide),?_⟩,⟨(table b).mpr (by decide),?_⟩,?_,?_⟩
  · intro d m h
    have := (table a).mp h; simp at this
    unfold Before; omega
  · intro d m h
    have := (table b).mp h; simp at this
    unfold Before; omega
  · intro m h
    have := (table a).mp h; simp at this
    omega
  · intro m h
    have := (table b).mp h; simp at this
    omega

def clean (t : Nat) := (List.range 9).all fun x =>
  decide ((ps t x).length ≤ 2) &&
    (walks (ps t) 9 x).all fun z => !(ps t x).contains z.1 || z.2 == 1

theorem irredundant (g : Good t) (x : Nat) (l : x < 9) :
    (ps t x).length ≤ 2 ∧ ∀ d ∈ ps t x, ∀ m, J t x d m → m=1 := by
  have a : clean t = true := by rcases g with rfl|rfl|rfl <;> decide
  have b := List.all_eq_true.mp a x (List.mem_range.mpr l)
  simp only [Bool.and_eq_true,decide_eq_true_eq,List.all_eq_true] at b
  refine ⟨b.1,fun d e m h => ?_⟩
  have z := b.2 (d,m) ((exactWalk (order g) l l).mpr h)
  simpa [e] using z

#print axioms irredundant
#print axioms strict
#print axioms lowest
#print axioms raw
end Older
end Walks
end Envelope
