import LayerDirect
namespace EndTrim
namespace Layers
namespace Graph
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

theorem pickLaw : xs∈picks n ys ↔ xs.length=n ∧ xs.Sublist ys := by
  induction ys generalizing n xs with
  | nil => cases n <;> simp [picks] <;> grind
  | cons y ys ih =>
    cases n with
    | zero => simp [picks];rintro rfl;exact List.nil_sublist _
    | succ n =>
      rw [picks,List.mem_append,List.mem_map,List.sublist_cons_iff,ih]
      constructor
      · rintro (⟨h,t⟩|⟨v,h,rfl⟩)
        · exact ⟨h,Or.inl t⟩
        obtain ⟨e,t⟩ := ih.mp h
        exact ⟨by simp [e],Or.inr ⟨v,rfl,t⟩⟩
      rintro ⟨h,t|⟨v,rfl,t⟩⟩
      · exact Or.inl ⟨h,t⟩
      exact Or.inr ⟨v,ih.mpr ⟨by simpa using h,t⟩,rfl⟩

theorem distinct (h : ys.Nodup) : (picks n ys).Nodup := by
  induction ys generalizing n with
  | nil => cases n <;> simp [picks]
  | cons y ys ih =>
    obtain ⟨s,t⟩ := List.nodup_cons.mp h
    cases n with
    | zero => simp [picks]
    | succ n =>
      rw [picks,List.nodup_append]
      refine ⟨ih t,List.Pairwise.map _ (fun _ _ a b => a (List.cons.inj b).2) (ih t),?_⟩
      rintro a u b v rfl
      obtain ⟨z,_,rfl⟩ := List.mem_map.mp v
      exact s ((pickLaw.mp u).2.subset List.mem_cons_self)

#print axioms pickLaw
end Graph
end Layers
end EndTrim
