import ForkPrice
namespace Envelope
namespace ForkTests
open AuditWalk Leaves
variable {i j x y c n m B d k e : Nat} {w : Word} {E : Extension}

theorem mixed (a : 2≤i) : Best (row i) ports i 2 := by
  have e : row i 0 i 1 ∧ row i 1 i 1 := by
    simp [row,expose,base,show i≠0 by omega,Panel.fork]
    exact ⟨.step .start (by simp),.step .start (by simp)⟩
  refine ⟨⟨1,1,e.1,⟨1,0,e.2,rfl,rfl⟩,rfl⟩,?_⟩
  intro y n p
  have t := Copies.common p
  simp only [row,base,ite_eq_right (show i≠0 by omega)] at t
  have z : y=i := Panel.hits t
  subst y
  obtain ⟨j,k,h,⟨u,v,g,_,rfl⟩,rfl⟩ := p
  have q : 0<j := by cases h.2 <;> omega
  have b : 0<u := by cases g.2 <;> omega
  unfold Before
  omega

theorem criterion (a : 2≤c) :
    (∃ k, Best (row i) ports c k ∧ k≤2) ↔ i=c := by
  constructor
  · rintro ⟨k,p,_⟩
    obtain ⟨_,_,t⟩ := Copies.common p.1 0 (by simp [ports])
    cases t with
    | start => omega
    | step p m => exact (stepEnd (.step p m)).1.symm
  rintro rfl
  exact ⟨2,mixed a,Nat.le_refl _⟩

theorem existsQuestion (c : Nat) (a : 2≤c) (u : c<n+2) (T : Nat) :
    ∃ q : Stable (n+2), Ballot.Later T q ∧
      ∀ i∈labels n, ∀ p : Policies (n+2), response p i q=true ↔ i=c := by
  have h := small (i:=0) (B:=n+2) (.inl rfl) (by omega)
  obtain ⟨q,l,v⟩ := Ballot.query (a:=0) (w:=[1]) h (by simp [visible])
    (by simp [Over,visible]) u 2 (T+(n+2)) (by omega)
  let r : Stable (n+2) := ⟨q,fun J b p t => (v J b p).trans (v J b t).symm⟩
  refine ⟨r,fun _ m => Nat.le_trans (Nat.le_add_right ..) (l _ m),?_⟩
  intro i m p
  simp only [response,decide_eq_true_eq]
  exact (v (row i) (small (present.mp m) (by omega)) (p i)).trans (criterion a)

#print axioms criterion
#print axioms existsQuestion
end ForkTests
end Envelope
