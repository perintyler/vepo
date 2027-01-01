import OrderedBags
namespace Resident
variable {Q R : Type} {k : Nat} {B : Nat → Bag R}
  {D : Q → Q → Prop} {A : Q → Bag R}

def Together (A : Q → Bag R) (r s : R) := ∃ q, A q r ∧ A q s
def Path (A : Q → Bag R) (k : Nat) (B : Nat → Bag R) :=
  Convex k B ∧ ∀ r s, Together A r s → ∃ i, i < k ∧ B i r ∧ B i s

/-- For free order, directed witnesses in both directions give an intersection. -/
theorem free (c : Convex k B) :
    Places Eq A k B ↔ (∀ _ : Q, 0 < k) ∧ Path A k B := by
  constructor
  · rintro ⟨t,b,_,a⟩
    refine ⟨fun q => Nat.zero_lt_of_lt (b q),c,?_⟩
    rintro r s ⟨q,x,y⟩
    exact ⟨t q,b q,a q r x,a q s y⟩
  · rintro ⟨pos,_,e⟩
    apply (pairLaw ⟨fun _ => rfl,fun _ _ _ => Eq.trans⟩ c).mpr
    refine ⟨pos,?_⟩
    rintro p _ rfl r s x y
    obtain ⟨i,b,u,v⟩ := e r s ⟨p,x,y⟩
    exact ⟨i,i,Nat.le_refl _,b,u,v⟩

def Works (D : Q → Q → Prop) (ok : Q → Bag R → Prop) (k : Nat) (B : Nat → Bag R) :=
  ∃ A, (∀ q, ok q (A q)) ∧ Places D A k B

variable {ok : Q → Bag R → Prop}

theorem choices (ord : Order D) (c : Convex k B) :
    Works D ok k B ↔ ∃ A, (∀ q, ok q (A q)) ∧ Pairs D A k B := by
  simp only [Works,pairLaw ord c]

theorem necessary (mand : ∀ q s, ok q s → ∀ r, A q r → s r)
    (h : Works D ok k B) : Places D A k B := by
  obtain ⟨F,v,t,b,o,a⟩ := h
  exact ⟨t,b,o,fun q r m => a q r (mand q _ (v q) r m)⟩

theorem core (mand : ∀ q s, ok q s → ∀ r, A q r → s r) (valid : ∀ q, ok q (A q)) :
    Works D ok k B ↔ Places D A k B :=
  ⟨necessary mand,fun h => ⟨A,valid,h⟩⟩

def Schedule (D : Q → Q → Prop) (A : Q → Bag R) (fit : Bag R → Prop) (k : Nat) :=
  ∃ B, Convex k B ∧ (∀ i, i < k → fit (B i)) ∧ Places D A k B

theorem pathLaw (fit : Bag R → Prop) :
    Schedule Eq A fit k ↔ (∀ _ : Q, 0 < k) ∧
      ∃ B, Path A k B ∧ ∀ i, i < k → fit (B i) := by
  constructor
  · rintro ⟨B,c,f,p⟩
    obtain ⟨b,d⟩ := (free c).mp p
    exact ⟨b,B,d,f⟩
  · rintro ⟨b,B,d,f⟩
    exact ⟨B,d.1,f,(free d.1).mpr ⟨b,d⟩⟩

#print axioms pathLaw
#print axioms choices
#print axioms core
end Resident
