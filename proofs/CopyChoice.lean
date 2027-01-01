import CopyDebit
namespace CutModel
namespace Transport
open Allocation
variable {vs : List Nat} {es : List Ticket} {s t : Volume} {i j n : Nat}

theorem increase (x y : Bits) :
    slack vs (⟨i,j,n+1⟩::es) s t x y=
    slack vs (⟨i,j,n⟩::es) s t x y-part (x i && y j) 1 := by
  simp only [slack,forced,part,Int.natCast_add,Int.natCast_one]
  cases x i <;> cases y j <;> simp <;> omega

theorem choose (a : vs.Nodup) (b : i∈vs) (c : j∈vs)
    (h : hall vs (⟨i,j,n+1⟩::es) s t) :
    hall vs (⟨i,j,n⟩::es) (debit s i 1) t ∨ hall vs (⟨i,j,n⟩::es) s (debit t j 1) := by
  by_cases bad : hall vs (⟨i,j,n⟩::es) (debit s i 1) t
  · exact Or.inl bad
  right
  intro u v
  obtain ⟨x,m⟩ := Classical.not_forall.mp bad
  obtain ⟨y,d⟩ := Classical.not_forall.mp m
  have e : slack vs (⟨i,j,n⟩::es) s t x y < part (x i) 1 := by
    unfold slack at *
    rw [payMass _ _ _ _ _ a b] at d
    omega
  have f := h x y
  have g := h u v
  have p := h (hi x u) (hi y v)
  have q := h (lo x u) (lo y v)
  rw [increase] at f g p q
  have z := uncross vs (⟨i,j,n⟩::es) s t x y u v
  have r : part (v j) 1 ≤ slack vs (⟨i,j,n⟩::es) s t u v := by
    cases l : x i <;> cases k : v j <;> cases o : u i <;> cases w : y j <;>
      simp [part,hi,lo,l,k,o,w] at * <;> omega
  unfold slack at r ⊢
  rw [payMass _ _ _ _ _ a c]
  omega

#print axioms choose
end Transport
end CutModel
