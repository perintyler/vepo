import CopyDecision
namespace CutModel
namespace Transport
open Allocation
variable {vs : List Nat} {es : List Ticket} {s t : Volume} {i j n : Nat}

def floorAt (k : Int) (vs : List Nat) (es : List Ticket) (s t : Volume) :=
  ∀ x y, k≤slack vs es s t x y

theorem allow (k : Int) (a : vs.Nodup) (b : i∈vs) (c : j∈vs)
    (h : floorAt k vs (⟨i,j,n+1⟩::es) s t) :
    floorAt k vs (⟨i,j,n⟩::es) (debit s i 1) t ∨ floorAt k vs (⟨i,j,n⟩::es) s (debit t j 1) := by
  by_cases bad : floorAt k vs (⟨i,j,n⟩::es) (debit s i 1) t
  · exact Or.inl bad
  right
  intro u v
  obtain ⟨x,m⟩ := Classical.not_forall.mp bad
  obtain ⟨y,d⟩ := Classical.not_forall.mp m
  have e : slack vs (⟨i,j,n⟩::es) s t x y < k+part (x i) 1 := by
    unfold slack at *
    rw [payMass _ _ _ _ _ a b] at d
    omega
  have f := h x y
  have g := h u v
  have p := h (hi x u) (hi y v)
  have q := h (lo x u) (lo y v)
  rw [increase] at f g p q
  have z := uncross vs (⟨i,j,n⟩::es) s t x y u v
  have r : k+part (v j) 1 ≤ slack vs (⟨i,j,n⟩::es) s t u v := by
    cases l : x i <;> cases vk : v j <;> cases o : u i <;> cases w : y j <;>
      simp [part,hi,lo,l,vk,o,w] at * <;> omega
  unfold slack at r ⊢
  rw [payMass _ _ _ _ _ a c]
  omega

#print axioms allow
end Transport
end CutModel
