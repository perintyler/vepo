import MenuSharp
namespace Envelope
namespace LiteralTest
namespace Menus
namespace Sharp
variable {p q i c n : Nat} {ts : List Item}

theorem boundZero {t : Item} (q : Nat) (a : t≠.old 0) (s : fare V (table p) t c n) :
    ∃ m, fare V (table q) t (better c) m ∧ m≤n := by
  have arm (b : Arm) (h : route V (table p) b c n) :
      ∃ m, route V (table q) b (better c) m ∧ m≤n := by
    obtain ⟨k,z,rfl⟩ := h
    obtain ⟨d,t,g⟩ := completed q z
    exact ⟨_,⟨d,t,rfl⟩,by omega⟩
  cases t with
  | old i =>
    have : i≠0 := fun t => a (congrArg _ t)
    simp only [fare,table] at s
    have : c≠3 := by omega
    simp only [fare,table,better,ite_eq_right this]
    exact ⟨1,by simp;omega⟩
  | site b d =>
    rcases s with t|t
    · obtain ⟨m,y,r⟩ := arm b t
      exact ⟨m,Or.inl y,r⟩
    obtain ⟨m,y,r⟩ := arm d t
    exact ⟨m,Or.inr y,r⟩

theorem improveZero (q : Nat) (a : Item.old 0∉ts) (s : total V (table p) ts c n) :
    ∃ m, total V (table q) ts (better c) m ∧ m≤n := by
  induction ts generalizing n with
  | nil => exact ⟨n,s,Nat.le_refl _⟩
  | cons t ts ih =>
    obtain ⟨j,k,b,d,rfl⟩ := s
    obtain ⟨l,y,g⟩ := boundZero q (fun h => a (List.mem_cons.mpr (Or.inl h.symm))) b
    obtain ⟨w,z,f⟩ := ih (fun h => a (List.mem_cons.mpr (Or.inr h))) d
    exact ⟨_,⟨l,w,y,z,rfl⟩,by omega⟩

theorem without (q : Nat) (a : Item.old 0∉ts) (s : win V (table p) ts c) :
    win V (table q) ts c := by
  obtain ⟨l,n,b,d⟩ := s
  obtain ⟨m,t,g⟩ := improveZero q a b
  have f : ∀ i k, total V (table q) ts i k → Before n c k i := by
    intro i k u
    obtain ⟨j,v,w⟩ := improveZero p a u
    have y := d _ _ v
    unfold Before better at y
    unfold Before
    split at y <;> omega
  have r := f _ _ t
  unfold Before better at r
  have e : better c=c := by unfold better;split <;> split at r <;> omega
  have u : m=n := by split at r <;> omega
  rw [e,u] at t
  exact ⟨l,n,t,f⟩

#print axioms without
end Sharp
end Menus
end LiteralTest
end Envelope
