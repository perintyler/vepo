import Divergence
namespace Siblings
variable {V E I A O X : Type}

theorem self (xs : List Bool) : common xs xs=xs.length := by
  induction xs <;> simp_all [common]

theorem symmetric (xs ys : List Bool) : common xs ys=common ys xs := by
  induction xs generalizing ys with
  | nil => cases ys <;> rfl
  | cons a xs ih =>
    cases ys with
    | nil => rfl
    | cons b ys => simp [common,ih,eq_comm]

theorem branch (xs ys zs : List Bool) (r : Nat)
    (l : r<xs.length) (byLen : r<ys.length) (e : common xs ys=r) :
    r+1 ≤ common ys zs ↔ common xs zs=r ∧ r<zs.length := by
  induction r generalizing xs ys zs with
  | zero =>
    cases xs with
    | nil => contradiction
    | cons a xs =>
      cases ys with
      | nil => contradiction
      | cons b ys =>
        cases zs with
        | nil => simp [common]
        | cons c zs =>
          cases a <;> cases b <;> cases c <;> simp [common] at e ⊢
  | succ r ih =>
    cases xs with
    | nil => contradiction
    | cons a xs =>
      cases ys with
      | nil => contradiction
      | cons b ys =>
        by_cases t : a=b
        · subst b
          simp [common] at e
          cases zs with
          | nil => simp [common]
          | cons c zs =>
            by_cases u : a=c
            · simpa [common,u] using ih xs ys zs (by simpa using l) (by simpa using byLen) e
            · simp [common,u]
        · simp [common,t] at e

def Rigid (key : X → List Bool) :=
  ∀ x y, common (key x) (key y)=(key x).length ↔ key x=key y

theorem long {key : X → List Bool} (h : Rigid key) {x y : X}
    (p : common (key x) (key y)<(key x).length) :
    common (key x) (key y)<(key y).length := by
  have e : key x≠key y := mt (h x y).mpr (Nat.ne_of_lt p)
  rw [symmetric]
  exact Nat.lt_of_le_of_ne (bound _ _) (mt (h y x).mp (Ne.symm e))

theorem child {key : X → List Bool} (h : Rigid key) {x y : X} {r}
    (l : r<(key x).length) (e : common (key x) (key y)=r) (z : X) :
    r+1≤common (key y) (key z) ↔ common (key x) (key z)=r := by
  have a := long h (x:=x) (y:=y) (by omega)
  rw [branch _ _ _ _ l (by omega) e]
  exact ⟨And.left,fun q => ⟨q,q ▸ long h (x:=x) (y:=z) (by omega)⟩⟩
#print axioms child
end Siblings
