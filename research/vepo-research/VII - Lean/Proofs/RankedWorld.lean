import ForkPopulation
namespace Envelope
namespace RankedFork
open AuditWalk Leaves
variable {I : Nat → Prop} {ids w xs : Word} {a b i j x y c n m B d k e T : Nat} {E : Extension}

def Below (I : Nat → Prop) (B : Nat) := ∀ x, I x → x<B
def World (I : Nat → Prop) (B i : Nat) := i≤B ∧ ¬I i

def row (I : Nat → Prop) (B i : Nat) : Row :=
  fun x c n => I x ∧ ((x=c ∧ n=0) ∨ (i<B ∧ c=i ∧ n=1))

def graph (ids : Word) (B i : Nat) : Edges :=
  if i<B then ids.map (fun x => (x,i)) else []

theorem edge : (x,c)∈graph ids B i ↔ i<B ∧ x∈ids ∧ c=i := by
  unfold graph
  split <;> simp <;> grind

theorem model (r : World (visible ids) B i) :
    expose ids (graph ids B i)=row (visible ids) B i := by
  funext x c n
  apply propext
  constructor
  · rintro ⟨p,t⟩
    refine ⟨p,?_⟩
    cases t with
    | start => exact .inl ⟨rfl,rfl⟩
    | step q v =>
      obtain ⟨u,s,f⟩ := edge.mp v
      cases q with
      | start => exact .inr ⟨u,f,rfl⟩
      | step _ g => exact (r.2 ((edge.mp g).2.2 ▸ s)).elim
  rintro ⟨v,(⟨rfl,rfl⟩|⟨u,rfl,rfl⟩)⟩
  · exact ⟨v,.start⟩
  exact ⟨v,.step .start (edge.mpr ⟨u,v,rfl⟩)⟩

theorem bounded (h : Below I B) : Bound I (row I B i) B := by
  refine ⟨h,?_⟩
  rintro x c n ⟨v,t⟩
  have := h _ v
  exact ⟨v,by omega⟩

theorem commonPath (p : Path E (row I B i) x c n) (u : c=i → i<B → False) :
    Path E (row I B j) x c n := by
  induction p with
  | old h =>
    rcases h with ⟨v,t|⟨s,g,_⟩⟩
    · exact .old ⟨v,.inl t⟩
    exact (u g s).elim
  | self f => exact .self f
  | step f m _ ih => exact .step f m (ih u)

theorem commonSum (p : Sum (Path E (row I B i)) w c n) (u : c=i → i<B → False) :
    Sum (Path E (row I B j)) w c n := by
  induction w generalizing n with
  | nil => exact p
  | cons _ _ ih =>
    obtain ⟨_,_,t,v,rfl⟩ := p
    exact ⟨_,_,commonPath t u,ih v,rfl⟩

#print axioms model
#print axioms commonSum
end RankedFork
end Envelope
