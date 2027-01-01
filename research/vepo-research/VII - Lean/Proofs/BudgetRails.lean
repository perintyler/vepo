import BudgetLift
namespace Envelope
namespace HistoryCaps
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {B d k m i j n a b c x y z t : Nat}

def rail (B : Nat) (b : Bool) (j : Nat) :=
  if j=0 then B else B+2*j-b.toNat

def tip (B k x : Nat) := B+2*k+1+x

def rails (I : Nat → Prop) (B k a : Nat) (D : Nat → Nat) : Extension where
  fresh z := (B≤z ∧ z≤B+2*k) ∨ ∃ x, I x ∧ z=tip B k x
  parents z := if z=B then [] else if z≤B+2*k then [if z≤B+2 then B else z-2]
    else let x := z-(B+2*k+1)
         [x,rail B (decide (x=a)) (min k (D x))]

variable {D : Nat → Nat} {b' : Bool}

theorem railRange (p : j≤k) : B≤rail B b' j ∧ rail B b' j≤B+2*k := by
  cases b' <;> simp [rail] <;> split <;> omega

theorem tipParents : (rails I B k a D).parents (tip B k x) =
    [x,rail B (decide (x=a)) (min k (D x))] := by
  simp [rails,tip,show B+2*k+1+x≠B by omega,show ¬B+2*k+1+x≤B+2*k by omega]

theorem legalRails (h : Bound I H B) : Legal I (rails I B k a D) := by
  constructor
  · refine ⟨B+2*k+1+B,fun z f => ?_⟩
    rcases f with _|⟨x,ix,rfl⟩
    · omega
    have := h.visible x ix
    unfold tip; omega
  refine ⟨id,fun z f => ?_⟩
  rcases f with ⟨l,u⟩|⟨x,ix,rfl⟩
  · simp only [rails,id,ite_eq_left u]
    split
    · simp
    simp only [List.mem_singleton]
    rintro y rfl
    right
    split <;> exact ⟨.inl (by omega),by omega⟩
  rw [tipParents]
  simp only [List.mem_cons,List.not_mem_nil,or_false,id]
  rintro y (rfl|rfl)
  · exact .inl ix
  have r := railRange (B:=B) (b':=decide (x=a)) (Nat.min_le_left k (D x))
  exact .inr ⟨.inl r,by unfold tip;omega⟩

theorem apartRails (h : Bound I H B) : Separate I H (rails I B k a D) := by
  have fresh : ∀ z, z<B → ¬(rails I B k a D).fresh z := by
    rintro z l (r|⟨i,_,rfl⟩)
    · omega
    unfold tip at l;omega
  exact ⟨fun x ix => fresh x (h.visible x ix),
    fun x c n r => ⟨(h.row _ _ _ r).1,fresh c (h.row _ _ _ r).2⟩⟩

#print axioms legalRails
#print axioms apartRails
end HistoryCaps
end Envelope
