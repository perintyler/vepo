import OneDefect
namespace Pins

def scan (i : Nat) (b : Bool) : Nat → Tree Nat
  | 0 => .stop
  | l+1 => .ask (i+1) (fun z => if z=b then .stop else scan (i+1) z l)

def solve (m : Nat) := Tree.ask 0 (fun b => scan 0 b (m-1))

theorem scanSize (i : Nat) (b : Bool) (l : Nat) : leaves (scan i b l) = l+1 := by
  induction l generalizing i b with
  | zero => rfl
  | succ l ih =>
    cases b <;> simp [scan,leaves,ih] <;> omega

theorem solveSize {m : Nat} (u : 0 < m) : leaves (solve m) = 2*m := by
  simp [solve,leaves,scanSize]
  omega

theorem locate {m : Nat} (odd : m%2=1) (l i : Nat) (endpt : i+l+1=m)
    (x : Input Nat) (a : Bool) (h : x i = alt a i) :
    ∃ j, j < m ∧ Fixed (fun y => y 0=a ∧ y i=x i ∧
      index y (scan i (x i) l) = index x (scan i (x i) l)) (j,turn m j) := by
  induction l generalizing i with
  | zero =>
    refine ⟨i,by omega,a,?_⟩
    rintro y ⟨u,v,_⟩
    have ev : i%2=0 := by omega
    simp [v,h,turn,show i+1=m by omega,u,alt,ev]
  | succ l ih =>
    by_cases eq : x (i+1) = x i
    · refine ⟨i,by omega,x i,?_⟩
      rintro y ⟨_,v,t⟩
      rw [scan] at t
      have edge := (branch t).1
      exact ⟨v,by simp [turn,show i+1≠m by omega,edge,eq]⟩
    have next : x (i+1) = alt a (i+1) := by
      rw [flip,← h]
      cases e : x (i+1) <;> cases p : x i <;> simp_all
    obtain ⟨j,d,b,w⟩ := ih (i+1) (by omega) next
    refine ⟨j,d,b,?_⟩
    rintro y ⟨u,_,t⟩
    rw [scan] at t
    obtain ⟨f,g⟩ := branch t
    exact w y ⟨u,f,by simpa only [eq,↓reduceIte] using g⟩

theorem solveCloses {m : Nat} (odd : m%2=1) : Closes (cycle m) 1 (solve m) := by
  intro x
  obtain ⟨j,h,b,c⟩ := locate odd (m-1) 0 (by omega) x (x 0) (by simp [alt])
  apply positive.mpr
  refine ⟨j,h,b,?_⟩
  intro y e
  unfold solve at e
  obtain ⟨v,t⟩ := branch e
  exact c y ⟨v,v,t⟩

#print axioms solveCloses
end Pins
