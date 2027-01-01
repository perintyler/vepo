import FiniteCalls
import PairsInequality
namespace FixedGrid
open Shared Receipts Receipts.Policy Groups.Footprints PairBound
open Classical
abbrev Tests (n g d : Nat) := Fin n → Mask (Fin g × Fin d)
variable {n g d : Nat}

def worlds (g d : Nat) := withNone (family (List.finRange g) (List.finRange d))

def Feasible (g d n : Nat) := ∃ T : Tests n g d, Recover (worlds g d) id T

def Supply (T : Tests n g d) := ∀ f, worlds g d f →
  ∀ p, ¬f p → ∃ r, T r p ∧ Clear (T r) f

theorem sufficesOnly {T : Tests n g d} : Recover (worlds g d) id T ↔ Supply T := by
  rw [fixed]
  constructor
  · intro w f z x a
    obtain ⟨r,c,y,b,e⟩ := w.2 f z x a
    exact ⟨r,(show y=x from e) ▸ b,c⟩
  · intro h
    refine ⟨?_,?_⟩
    · intro f k rf rk eq
      funext x
      apply propext
      by_cases a : f x
      · by_cases b : k x
        · exact iff_of_true a b
        obtain ⟨r,m,c⟩ := h k rk x b
        exact False.elim ((eq r).mpr c x m a)
      obtain ⟨r,m,c⟩ := h f rf x a
      exact iff_of_false a ((eq r).mp c x m)
    · intro f z x a
      obtain ⟨r,b,c⟩ := h f z x a
      exact ⟨r,c,x,b,rfl⟩

def Omit (T : Tests n g d) (i : Fin g) (r : Fin n) := ∀ x, ¬T r (i,x)
def Solo (T : Tests n g d) (i : Fin g) (r : Fin n) (x : Fin d) :=
  T r (i,x) ∧ ∀ y, T r (i,y) → y=x

variable {T : Tests n g d} {i j : Fin g} {x y : Fin d} {r : Fin n}

theorem damaged (i : Fin g) (x : Fin d) : worlds g d (lossAt i x) :=
  .inl ⟨i,List.mem_finRange _,x,List.mem_finRange _,rfl⟩

theorem privateRow (h : Supply T) (i : Fin g) (x : Fin d) : ∃ r, Solo T i r x := by
  obtain ⟨r,m,c⟩ := h _ (damaged i x) (i,x) (by simp [lossAt])
  exact ⟨r,m,localClear.mp c⟩

theorem distinct {s : Fin d → Fin n} (p : ∀ z, Solo T i (s z) z)
    {x y} (e : s x=s y) : x=y := by
  have z := (p x).1
  rw [e] at z
  exact (p y).2 _ z

theorem twice {s t : Fin d → Fin n} (a : ∀ {x y}, s x=s y → x=y)
    (b : ∀ {x y}, t x=t y → x=y) (sep : ∀ x y, s x≠t y) : d+d≤n := by
  have nd : ((List.finRange d).map s ++ (List.finRange d).map t).Nodup := by
    rw [List.nodup_append]
    refine ⟨List.Pairwise.map _ (fun _ _ ne e => ne (a e)) (List.nodup_finRange _),
      List.Pairwise.map _ (fun _ _ ne e => ne (b e)) (List.nodup_finRange _),?_⟩
    intro x hx y hy
    obtain ⟨z,_,rfl⟩ := List.mem_map.mp hx
    obtain ⟨w,_,rfl⟩ := List.mem_map.mp hy
    exact sep z w
  simpa using nd.length_le_of_subset (l₂:=List.finRange n) (fun _ _ => List.mem_finRange _)

theorem forced (h : Supply T) (ne : i≠j) (x : Fin d)
    (miss : ∀ r, T r (i,x) → ¬Omit T j r) :
    ∃ s : Fin d → Fin n, ∀ y, T (s y) (i,x) ∧ Solo T j (s y) y := by
  have f (y : Fin d) : ∃ r, T r (i,x) ∧ Solo T j r y := by
    obtain ⟨r,m,c⟩ := h _ (damaged j y) (i,x) (fun k => ne k.1)
    have z := localClear.mp c
    have a : T r (j,y) := by
      apply Classical.byContradiction
      intro no
      exact miss r m (fun w u => no (z w u ▸ u))
    exact ⟨r,m,a,z⟩
  exact ⟨fun y => choose (f y),fun y => choose_spec (f y)⟩

#print axioms sufficesOnly
end FixedGrid
