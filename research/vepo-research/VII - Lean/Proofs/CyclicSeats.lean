import LossPacking
namespace Windows
open Obstructions

def Interval (k : Nat) (e : Mask) :=
  ∀ a i b, a ≤ i → i ≤ b → b < k → e a → e b → e i

def Simple (F : System) (k : Nat) :=
  ∀ e, ¬ F e → ∃ d, (∀ i, i < k → d i → e i) ∧ Interval k d ∧ ¬ F d

def start (w : Nat → Nat) : Nat → Nat
  | 0 => 0
  | i+1 => start w i + w i

def has (w : Nat → Nat) {g : Nat} (a : Fin g) (i : Nat) :=
  ∃ s, s < w i ∧ (start w i + s) % g = a.val

def Cyclic (F : System) (w : Nat → Nat) (_k g : Nat) :=
  ∀ a : Fin g, F (fun i => ¬ has w a i)

variable {k g : Nat} {F : System} {w : Nat → Nat}

theorem allocate (p : Cyclic F w k g) : Packs F w k g := by
  classical
  let s (a : Fin g) (i : Nat) := if h : has w a i then Classical.choose h else 0
  have spec (a : Fin g) (i : Nat) (b : ¬ ¬ has w a i) :
      s a i < w i ∧ (start w i + s a i) % g = a.val := by
    have h := Classical.byContradiction b
    simp only [s,h,↓reduceDIte]
    exact Classical.choose_spec h
  refine ⟨_,s,p,fun a i _ h => (spec a i h).1,?_⟩
  intro a b i _ u v eq
  exact Fin.ext (by rw [← (spec a i u).2,← (spec b i v).2,eq])

theorem residue (x : Nat) (a : Fin g) : ∃ z, z < g ∧ (x+z)%g = a.val := by
  have ag := a.isLt
  have b := Nat.mod_lt x (show 0<g by omega)
  by_cases l : x%g ≤ a.val
  · refine ⟨a.val-x%g,by omega,?_⟩
    rw [← Nat.mod_add_mod,show x%g + (a.val-x%g) = a.val by omega,Nat.mod_eq_of_lt a.isLt]
  · refine ⟨a.val+g-x%g,by omega,?_⟩
    rw [← Nat.mod_add_mod,show x%g + (a.val+g-x%g) = a.val+g by omega,
      Nat.add_mod_right,Nat.mod_eq_of_lt a.isLt]

theorem ticket {e : Mask} {j : Nat} (b : j < cost w e k) :
    ∃ i, i < k ∧ e i ∧ cost w e i ≤ j ∧ j < cost w e i + w i := by
  induction k with
  | zero => rw [cost] at b; omega
  | succ k ih =>
    by_cases l : j < cost w e k
    · obtain ⟨i,h,m⟩ := ih l
      exact ⟨i,by omega,m⟩
    rw [cost] at b
    split at b
    · exact ⟨k,by omega,by assumption,by omega,b⟩
    · omega

theorem sweep {e : Mask} (c : Interval k e) (b : g ≤ cost w e k) (a : Fin g) :
    ∃ i, i < k ∧ e i ∧ has w a i := by
  have ag := a.isLt
  obtain ⟨i,_,h,_⟩ := ticket (w:=w) (e:=e) (k:=k) (j:=0) (by omega)
  obtain ⟨u,m,l⟩ := Resident.leastNat (P:=e) (n:=i) h
  obtain ⟨z,t,v⟩ := residue (start w u) a
  obtain ⟨j,jk,p,y,r⟩ := ticket (w:=w) (e:=e) (k:=k) (j:=z) (by omega)
  have base : cost w e u = 0 := by
    have f (i : Nat) (d : i ≤ u) : cost w e i = 0 := by
      induction i with
      | zero => rfl
      | succ i ih =>
        have no : ¬ e i := fun a => by have := l i a; omega
        rw [cost,ih (by omega)]
        simp [no]
    exact f u (by omega)
  have run (i : Nat) (d : u ≤ i) (r : i ≤ j) : start w i = start w u + cost w e i := by
    induction d with
    | refl => simp [base]
    | @step i d ih =>
      rw [start,ih (by omega),cost]
      simp [c u i j d (by omega) jk m p,Nat.add_assoc]
  refine ⟨j,jk,p,z-cost w e j,by omega,?_⟩
  rw [run j (l j p) (by omega),show start w u + cost w e j + (z-cost w e j) =
      start w u + z by omega,v]

theorem cyclic (simpF : Simple F k) (h : Robust F w k g) : Cyclic F w k g := by
  intro a
  apply Classical.byContradiction
  intro no
  obtain ⟨d,sub,c,bad⟩ := simpF _ no
  have b : g ≤ cost w d k := Nat.le_of_not_gt (fun l => bad (h d l))
  obtain ⟨i,l,p,m⟩ := sweep c b a
  exact sub i l p m

#print axioms allocate
#print axioms sweep
#print axioms cyclic
end Windows
