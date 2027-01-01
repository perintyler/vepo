import BoxSwap
namespace Envelope
namespace Rewire
namespace Linear
variable {E F G D : Graph} {I P Q A C : Nat → Prop} {w : Word}
  {x y i j k d n a b c B t : Nat}

def Layer (E : Graph) (d : Nat) (A C : Nat → Prop) : Graph := fun x y =>
  ∃ i j, E i j ∧ (x=d+i ∨ x=i ∧ A i) ∧ (y=d+j ∨ y=j ∧ C j)

theorem layerSub {U V : Nat → Prop} (h : ∀ x, A x → U x) (g : ∀ y, C y → V y) :
    Sub (Layer E d A C) (Layer E d U V) := by
  rintro x y ⟨i,j,e,p,q⟩
  exact ⟨i,j,e,Or.imp id (fun t => ⟨t.1,h _ t.2⟩) p,Or.imp id (fun t => ⟨t.1,g _ t.2⟩) q⟩

theorem layerBox (h : Box I E B) (l : d≤3*B) :
    Box I (Layer E d A C) (4*B) := by
  refine ⟨fun i p => by have := h.1 i p;omega,?_⟩
  rintro x y ⟨i,j,e,p,q⟩
  obtain ⟨u,v⟩ := h.2 _ _ e
  rcases p with rfl|⟨rfl,_⟩ <;> rcases q with rfl|⟨rfl,_⟩ <;> omega

theorem exitPath (p : Route E i j (n+1)) (s : x=d+i ∨ x=i ∧ A i) (e : C j) :
    Route (Layer E d A C) x j (n+1) := by
  induction n generalizing i x with
  | zero =>
    cases p with
    | step u v =>
      cases v
      exact .step ⟨_,_,u,s,.inr ⟨rfl,e⟩⟩ (.self _)
  | succ n ih =>
    cases p with
    | step u v => exact .step ⟨_,_,u,s,.inl rfl⟩ (ih v (.inl rfl))

theorem route (p : Route E i j n) (s : A i) (e : C j) :
    Route (Layer E d A C) i j n := by
  cases n with
  | zero => cases p;exact .self _
  | succ n => exact exitPath p (.inr ⟨rfl,s⟩) e

theorem unionBox (a : Box I E B) (b : Box I F B) : Box I (union E F) B :=
  ⟨a.1,fun _ _ p => Or.elim p (a.2 _ _) (b.2 _ _)⟩

#print axioms route
end Linear
end Rewire
end Envelope
