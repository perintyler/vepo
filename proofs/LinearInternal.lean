import LinearBound
namespace Envelope
namespace Rewire
namespace Linear
variable {E F G D : Graph} {I P Q A C : Nat → Prop} {w : Word}
  {x y i j k d n a b c B t : Nat}

def outside (D : Graph) (I : Nat → Prop) : Graph := fun x y => D x y ∧ ¬I x

theorem splitRoute (r : Route D i j n) :
    Route (outside D I) i j n ∨
    ∃ x a b, I x ∧ Route D i x a ∧ Route D x j b ∧ n=a+b := by
  induction r with
  | self => exact .inl (.self _)
  | @step i y j k e p ih =>
    by_cases t : I i
    · exact .inr ⟨i,0,k+1,t,.self _,.step e p,by omega⟩
    rcases ih with g|⟨x,a,b,v,u,w,rfl⟩
    · exact .inl (.step ⟨e,t⟩ g)
    exact .inr ⟨x,a+1,b,v,.step e u,w,by omega⟩

def Origin (E F : Graph) (B y : Nat) := if 2*B≤y ∧ y<3*B then F else E

theorem internal (h : Match I E F B) (e : outside (stage I E F B P Q t) I x y)
    (l : B≤y) : B≤x ∧ Origin E F B x=Origin E F B y ∧
      Origin E F B y (x%B) (y%B) := by
  obtain ⟨a,v⟩ := e
  have mod1 (u) (w : u<B) : (B+u)%B=u := by simp [Nat.mod_eq_of_lt w]
  have mod2 (u) (w : u<B) : (2*B+u)%B=u := by simp [Nat.mod_eq_of_lt w]
  have mod3 (u) (w : u<B) : (3*B+u)%B=u := by simp [Nat.mod_eq_of_lt w]
  rcases a with (⟨i,j,r,p,q⟩|⟨i,j,r,p,q⟩)|⟨i,j,r,p,q⟩
  · obtain ⟨m,n⟩ := h.left.2 _ _ r
    have u : x=B+i := p.resolve_right (fun z => v (z.1.symm ▸ z.2))
    have z : y=B+j := q.resolve_right (by intro f;omega)
    rw [u,z,mod1 _ m,mod1 _ n]
    unfold Origin
    split <;> split <;> first | omega | exact ⟨by omega,rfl,r⟩
  · obtain ⟨m,n⟩ := h.right.2 _ _ r
    have u : x=2*B+i := p.resolve_right (fun z => v (z.1.symm ▸ z.2))
    have z : y=2*B+j := q.resolve_right (by intro f;omega)
    rw [u,z,mod2 _ m,mod2 _ n]
    unfold Origin
    split <;> split <;> first | omega | exact ⟨by omega,rfl,r⟩
  obtain ⟨m,n⟩ := h.left.2 _ _ r
  have u : x=3*B+i := p.resolve_right (fun z =>
    v (z.1.symm ▸ (boundedMark h.left z.2.choose_spec).1))
  have z : y=3*B+j := q.resolve_right (by intro f;omega)
  rw [u,z,mod3 _ m,mod3 _ n]
  unfold Origin
  split <;> split <;> first | omega | exact ⟨by omega,rfl,r⟩

#print axioms internal
end Linear
end Rewire
end Envelope
