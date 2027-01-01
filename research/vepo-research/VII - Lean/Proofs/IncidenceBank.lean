import IncidenceObserver
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}

def bank (n d : Nat) (R : Graph) (side : Bool) : Graph := fun x y =>
  (Source n x ∧ y=0) ∨
  (∃ i<n, ∃ a<n, x=src i ∧ y=d+a ∧ (if side then R i a else i=a)) ∨
  (∃ a<n, ∃ j<n, x=d+a ∧ y=dst n j ∧ (if side then a=j else R a j))

variable {s u : Bool}

theorem bankEdges (l : cutoff n≤d) (e : bank n d R s x y) :
    (Source n x ∧ (y=0 ∨ ¬vis n y)) ∨ (¬vis n x ∧ ∃ j<n, y=dst n j) := by
  rcases e with ⟨v,g⟩|⟨i,p,a,q,rfl,rfl,_⟩|⟨a,p,j,q,rfl,rfl,_⟩
  · exact .inl ⟨v,.inl g⟩
  · exact .inl ⟨⟨i,p,rfl⟩,.inr (by unfold vis;omega)⟩
  exact .inr ⟨by unfold vis;omega,j,q,rfl⟩

theorem bankBox (l : cutoff n≤d) : Box (vis n) (bank n d R s) (d+n) := by
  refine ⟨by unfold vis;intros;omega,?_⟩
  rintro x y (⟨⟨i,p,rfl⟩,rfl⟩|⟨i,p,a,q,rfl,rfl,_⟩|⟨a,p,j,q,rfl,rfl,_⟩) <;>
    simp only [src,dst,cutoff] at * <;> omega

theorem outgoing (l : cutoff n≤d) (p : i<n) (e : bank n d R s (src i) x) :
    x=0 ∨ ∃ a<n, x=d+a ∧ (if s then R i a else i=a) := by
  rcases e with ⟨_,t⟩|⟨k,_,a,q,t,g,v⟩|⟨_,_,_,_,t,_⟩
  · exact .inl t
  · have := Nat.add_left_cancel t
    subst k
    exact .inr ⟨a,q,g,v⟩
  unfold cutoff at l
  unfold src at t
  omega

theorem incoming (l : cutoff n≤d) (p : j<n) (e : bank n d R s x (dst n j)) :
    ∃ a<n, x=d+a ∧ (if s then a=j else R a j) := by
  rcases e with ⟨_,t⟩|⟨_,_,_,_,_,t,_⟩|⟨a,q,k,_,g,t,v⟩
  · unfold dst at t;omega
  · unfold cutoff at l;unfold dst at t;omega
  have := Nat.add_left_cancel t
  subst k
  exact ⟨a,q,g,v⟩

theorem path (l : cutoff n≤d) (p : i<n) (q : j<n)
    (e : bank n d R s (src i) x) (f : bank n d R s x (dst n j)) : R i j := by
  obtain ⟨a,_,g,t⟩ := incoming l q f
  rcases outgoing l p e with z|⟨b,_,h,u⟩
  · unfold cutoff at l;omega
  have : a=b := by omega
  subst b
  cases s <;> simp at u t <;> grind

theorem support (p : i<n) (q : j<n) (t : R i j) :
    ∃ x, bank n d R s (src i) x ∧ bank n d R s x (dst n j) := by
  cases s with
  | false =>
    exact ⟨d+i,.inr (.inl ⟨i,p,i,p,rfl,rfl,rfl⟩),.inr (.inr ⟨i,p,j,q,rfl,rfl,t⟩)⟩
  | true =>
    exact ⟨d+j,.inr (.inl ⟨i,p,j,q,rfl,rfl,t⟩),.inr (.inr ⟨j,q,j,q,rfl,rfl,rfl⟩)⟩

theorem bankForm (l : cutoff n≤d) : Form n R (bank n d R s) :=
  ⟨fun i p => .inl ⟨⟨i,p,rfl⟩,rfl⟩,fun _ _ e => bankEdges l e,
    fun _ p _ q => ⟨support p q,fun ⟨_,e,f⟩ => path l p q e f⟩⟩

#print axioms bankForm
end Incidence
end Rewire
end Envelope
