import Boundary
import Reserve
namespace Groups

def Rich (t i g h : Nat) : Prop :=
  h=0 ∨ 2≤i ∧ (g+(i+1)*(i+1) ≤ u t i ∨ g=u t i ∧ trigger t i)

def Reach (t : Nat) := ∀ i g h, h≤g → h<i+1 → g≤u t i → (i+1)*g+h≤2^t →
    Rich t i g h → Pack t (i+1) g h

theorem plain {t i g} (p : Reach t) (d : g≤u t i) : Pack t (i+1) g 0 :=
  p i g 0 (by omega) (by omega) d
    (by simpa using Nat.le_trans (Nat.mul_le_mul_left (i+1) d) (leaves t i)) (.inl rfl)

theorem saturated {t i} (d : trigger t i) : 2^t < (i+1)*(u t i+1) := by
  cases i with
  | zero => simp [u]
  | succ i =>
    apply Nat.lt_of_not_ge
    intro z
    have f := slope t i z
    have a := leaves t (i+1)
    unfold trigger at d
    change 2^t < (i+3)*u t (i+2)+u t (i+1) at d
    rw [Nat.succ_mul] at a
    omega

theorem promoted {t i e} (p : Reach t) (tr : trigger t i) (a : 0<e)
    (b : e≤u t i) (m : (i+1)*u t i+e≤2^t) : Pack t (i+1) (u t i) e := by
  have z := saturated tr
  rw [Nat.mul_add,Nat.mul_one] at z
  have hi : 2≤i := by
    by_cases d : i=1
    · subst i
      cases t with
      | zero => simp [u] at b; omega
      | succ t => rw [Nat.pow_succ] at m z; omega
    by_cases c : i=0
    · subst i; simp [u] at m; omega
    omega
  exact p _ _ _ b (by omega) (Nat.le_refl _) m (.inr ⟨hi,.inr ⟨rfl,tr⟩⟩)

theorem shallow {t i g h} (p : Reach t) (z : h≤g) (pos : 0<h) (size : h<i+3)
    (reserve : g+(i+3)*(i+3) ≤ u t (i+2)+u t (i+1))
    (small : g ≤ u t (i+1)+h) : Pack (t+1) (i+3) g h := by
  have deep : i+4≤t := by
    by_cases low : t≤i+3
    · have := tiny low; omega
    omega
  have n : h≤u t (i+3) :=
    Nat.le_trans (by omega) (Nat.le_trans (edgeLow (i+1)) (taller deep _))
  have l : Pack t (i+3) h h :=
    pad (plain p n) (Nat.le_refl _) (Nat.le_refl _) (by omega) (.inr (by omega))
  have r := plain p (show g-h≤u t (i+1) by omega)
  refine step (y:=h) (x:=g-h) (e:=0) (Nat.le_refl _) (by omega) (by omega) l r ?_
  have e := Nat.le_trans (exponential i) (Nat.pow_le_pow_right (by decide) deep)
  have v := leaves t (i+1)
  have w := Nat.mul_le_mul_right (u t (i+1)) (show 2≤i+1+1 by omega)
  have f := Nat.mul_le_mul_left (i+3) (show h+1≤i+3 by omega)
  rw [Nat.mul_add,Nat.mul_one] at f
  change (i+3)*h+h+(g-h-0)≤2^t
  omega

#print axioms promoted
#print axioms shallow
end Groups
