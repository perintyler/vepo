import ForkLaw
namespace Envelope
namespace Arms
variable {d r M n : Nat}

theorem tile : Enough d (r+1) M ↔
    ∃ s, d+1 ≤ r*s ∧ d+1+r+s ≤ M := by
  unfold Enough
  rw [Nat.add_sub_cancel,Nat.succ_mul]
  constructor
  · rintro ⟨h,t⟩
    have l := Nat.lt_of_mul_lt_mul_left (show r*d < r*(M-(r+1)) by omega)
    refine ⟨M-(r+1)-d,?_,by omega⟩
    rw [Nat.mul_sub]
    omega
  rintro ⟨s,a,b⟩
  have l := Nat.mul_le_mul_left r (show s+d ≤ M-(r+1) by omega)
  rw [Nat.mul_add] at l
  exact ⟨by omega,by omega⟩

theorem squareBound (x y : Nat) : 4*(x*y) ≤ (x+y)*(x+y) := by
  have aux (v w : Nat) (a : v ≤ w) : 4*(v*w) ≤ (v+w)*(v+w) := by
    obtain ⟨t,rfl⟩ := Nat.exists_eq_add_of_le a
    have eq : (v+(v+t))*(v+(v+t)) = 4*(v*(v+t))+t*t := by grind
    omega
  rcases Nat.le_total x y with h|h
  · exact aux x y h
  rw [Nat.mul_comm x y,Nat.add_comm x y]
  exact aux y x h

theorem balanced : (∃ r s : Nat, 0 < r ∧ d+1 ≤ r*s ∧ r+s ≤ n) ↔
    4*(d+1) ≤ n*n := by
  constructor
  · rintro ⟨r,s,_,a,b⟩
    exact Nat.le_trans (Nat.mul_le_mul_left 4 a)
      (Nat.le_trans (squareBound r s) (Nat.mul_le_mul b b))
  intro h
  have t : 2 ≤ n := by
    by_cases l : n ≤ 1
    · have := Nat.mul_le_mul l l
      omega
    omega
  let x := n/2
  have cases : n=x+x ∨ n=x+x+1 := by unfold x;omega
  refine ⟨x,n-x,by unfold x;omega,?_,by unfold x;omega⟩
  rcases cases with a|a
  · rw [show n-x=x by omega]
    have eq : n*n = 4*(x*x) := by rw [a];grind
    omega
  rw [show n-x=x+1 by omega]
  have eq : n*n = 4*(x*(x+1))+1 := by rw [a];grind
  omega

def RoomFor (d M : Nat) := 4*(d+1) ≤ (M-(d+1))*(M-(d+1))

theorem chooseArity (a : 0 < d) (M : Nat) :
    (∃ m, Reduced d m M) ↔ RoomFor d M := by
  unfold RoomFor
  rw [← balanced]
  constructor
  · rintro ⟨m,h⟩
    obtain ⟨l,p⟩ := (reducedSharp a m M).mp h
    cases m with
    | zero => omega
    | succ r =>
      obtain ⟨s,u,t⟩ := tile.mp p
      exact ⟨r,s,by omega,u,by omega⟩
  rintro ⟨r,s,l,t,u⟩
  exact ⟨r+1,(reducedSharp a _ _).mpr ⟨by omega,tile.mpr ⟨s,t,by omega⟩⟩⟩

theorem pairPrice (a : 0 < d) (M : Nat) :
    Reduced d 2 M ↔ 2*d+3 ≤ M := by
  rw [reducedSharp a]
  simp [Enough]
  omega

theorem chooseOne {F : Extension → Prop} (a : 0 < d) (M : Nat) (allows : ∀ E, Binary E → F E) :
    (∃ m, Limited d m M 1 F) ↔ 2*d+3 ≤ M ∨ RoomFor d (M-1) := by
  constructor
  · rintro ⟨m,h⟩
    obtain ⟨l,p⟩ := forkLower a h
    by_cases g : m=2
    · subst m
      exact .inl ((pairPrice a _).mp ((reducedSharp a _ _).mpr ⟨l,p.1⟩))
    have z := p.1.1
    rw [show M=M-1+1 by omega] at h
    exact .inr ((chooseArity a _).mp ⟨m,oneLess a (by omega) h⟩)
  rintro (b|b)
  · have h := (reducedSharp a _ _).mp ((pairPrice a _).mpr b)
    exact ⟨2,(forkLaw a _ _ _ allows).mpr ⟨h.1,h.2,by omega,fun z => by omega⟩⟩
  obtain ⟨m,h⟩ := (chooseArity a _).mpr b
  obtain ⟨l,p⟩ := (reducedSharp a _ _).mp h
  have z := p.1
  have y := forkLower a (oneMore a h)
  rw [show M-1+1=M by omega] at y
  exact ⟨m,(forkLaw a _ _ _ allows).mpr y⟩

theorem oneOptimal {F : Extension → Prop} (a : 3 ≤ d) (M : Nat)
    (allows : ∀ E, Binary E → F E) :
    (∃ m, Limited d m M 1 F) ↔ RoomFor d (M-1) := by
  rw [chooseOne (by omega) M allows]
  refine ⟨fun h => h.elim (fun b => ?_) id,Or.inr⟩
  exact balanced.mp ⟨2,d-1,by omega,by omega,by omega⟩

#print axioms oneOptimal
#print axioms chooseArity
#print axioms chooseOne
end Arms
end Envelope
