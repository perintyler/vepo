import ScalarCache
namespace Envelope
namespace Scalar
open Copies Cells SignedFace Pricing
variable {m a i j k n x : Nat} {w : Word}

def Goal (m a i : Nat) :=
  ∃ z, Face (domain m) (data m a) [0] [0] [] i z

theorem enabled (a : Nat) (l : 0 < m) :
    Present (domain m) (data m a) [0] i ↔ i=A m ∨ i=B m ∨ privateID m i := by
  constructor
  · intro p
    obtain ⟨_,h,_⟩ := reached (p 0 (by simp))
    exact h.2.imp_right (fun y => y.imp_right And.left)
  intro h
  have r : i ∈ (retained (saved m) [0]).map Seed.label := by
    rw [owners];simp only [List.mem_cons,PrivateQuery.listed];exact h
  obtain ⟨e,g,rfl⟩ := List.mem_map.mp r
  exact owner (cache a l) g
theorem price0 (p : Present (domain m) (data m a) [0] i) :
    val (data m a) [0] [] i = (fee m a 0 i : Int) := by
  have t := (shortest (reached (p 0 (by simp)))).1.2
  simp [val,cost,t]

theorem names (l : 0 < m) : Goal m a i ↔ i=A m ∨ privateID m i ∧ a≠i := by
  have p := (enabled (i:=A m) a l).mpr (Or.inl rfl)
  have e : val (data m a) [0] [] (A m) = 0 := by
    rw [price0 p];unfold fee A B;split <;> grind
  constructor
  · rintro ⟨z,t,y,h⟩
    have d := h _ p
    rw [price0 t] at y
    have r := (enabled a l).mp t
    unfold fee A B privateID at *
    grind
  intro h
  have z := (enabled (i:=i) a l).mpr (h.imp_right (fun g => Or.inr g.1))
  refine ⟨0,z,?_,fun j t => by rw [price0 t];omega⟩
  rw [price0 z]
  unfold fee A B privateID at *
  grind

theorem test (p : privateID m i) :
    reply m a [0,0,i] i 2 ↔ a≠i := by
  obtain ⟨b,l⟩ := p
  have f := Nat.ne_of_gt b
  have z : i≠B m := by unfold B;omega
  constructor
  · rintro ⟨_,s,_⟩ rfl
    have h := (sum.mp s).2
    simp [amount,z,l,zeros,rest,f] at h
  intro y
  refine ⟨by simp,?_,fun j n t => ?_⟩
  · apply sum.mpr
    simp [avail,domain,privateID,b,l,amount,z,Ne.symm y,rest,f]
    omega
  obtain ⟨c,g⟩ := sum.mp t
  have r := (c i (by simp)).2
  simp [amount,zeros,rest,f] at g
  unfold Before privateID A B at *
  grind

#print axioms names
#print axioms test
end Scalar
end Envelope
