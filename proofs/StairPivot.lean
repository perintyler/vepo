import ProfileWidth
namespace Staircase
variable {X Y : Type} {xs : List X} {ys : List Y} {a : X → Nat} {b : Y → Nat}
variable {x : X} {y : Y} {k j d : Nat}

def rows (a : X → Nat) (xs : List X) (j : Nat) := xs.countP (fun x => decide (a x<j))
def cols (b : Y → Nat) (ys : List Y) (d j : Nat) := ys.countP (fun y => decide (j+b y≤d))

def fits (a : X → Nat) (b : Y → Nat) (xs : List X) (ys : List Y) (d k : Nat) :=
  ∀ j, j≤d+1 → k≤rows a xs j+cols b ys d j

theorem above (b : Y → Nat) (ys : List Y) (d : Nat) : cols b ys d (d+1)=0 := by
  apply List.countP_eq_zero.mpr
  intro y _
  simp
  omega

theorem grows (a : X → Nat) (xs : List X) {i j : Nat} (p : i≤j) :
    rows a xs i≤rows a xs j := by
  unfold rows
  induction xs with
  | nil => simp
  | cons x xs ih =>
    rw [List.countP_cons,List.countP_cons]
    simp only [decide_eq_true_eq]
    split <;> split <;> omega

theorem witness (p : rows a xs j<rows a xs (j+1)) : ∃ x∈xs, a x=j := by
  apply Classical.byContradiction
  intro h
  have u : rows a xs j=rows a xs (j+1) := by
    apply List.countP_congr
    intro x m
    have e : a x≠j := fun z => h ⟨x,m,z⟩
    simp;omega
  omega

theorem pivot (p : k<rows a xs (d+1)) :
    ∃ x∈xs, a x≤d ∧ rows a xs (a x)≤k ∧ k<rows a xs (a x+1) := by
  induction d with
  | zero =>
    have e : rows a xs 0=0 := List.countP_eq_zero.mpr (by simp)
    obtain ⟨x,m,h⟩ := witness (j:=0) (by omega : rows a xs 0<rows a xs (0+1))
    exact ⟨x,m,by omega,by rw [h,e];omega,by rw [h];exact p⟩
  | succ d ih =>
    by_cases u : k<rows a xs (d+1)
    · obtain ⟨x,m,w,l,r⟩ := ih u
      exact ⟨x,m,by omega,l,r⟩
    obtain ⟨x,m,h⟩ := witness (Nat.lt_of_le_of_lt (Nat.le_of_not_gt u) p)
    exact ⟨x,m,by omega,by rw [h];omega,by rw [h];exact p⟩

theorem choose (p : fits a b xs ys d (k+1)) :
    ∃ x∈xs, ∃ y∈ys, a x+b y≤d ∧ k<rows a xs (a x+1) := by
  have r := p (d+1) (Nat.le_refl _)
  rw [above] at r
  obtain ⟨x,m,w,l,g⟩ := pivot (a:=a) (xs:=xs) (d:=d) (k:=k) (by omega)
  have s := p (a x) (by omega)
  have u : 0<cols b ys d (a x) := by omega
  obtain ⟨y,n,q⟩ := List.countP_pos_iff.mp u
  exact ⟨x,m,y,n,of_decide_eq_true q,g⟩

#print axioms choose
end Staircase
