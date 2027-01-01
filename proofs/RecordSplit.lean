import RecordNine
namespace CutModel
namespace Alignment
open Records
variable {t x y z : Word}

theorem fit (t x : Word) : score t x≤x.length := by
  obtain ⟨w,⟨_,a⟩,b⟩ := achieve t x
  rw [← b]
  exact a.length_le

theorem more (t : Word) (p : x.Sublist y) : score t x≤score t y := by
  obtain ⟨w,⟨a,b⟩,e⟩ := achieve t x
  rw [← e]
  exact bound _ _ _ ⟨a,b.trans p⟩

theorem join (s t x y : Word) :
    score s x+score t y≤score (s++t) (x++y) := by
  obtain ⟨w,⟨a,b⟩,p⟩ := achieve s x
  obtain ⟨v,⟨c,d⟩,q⟩ := achieve t y
  have u := bound _ _ _ ⟨a.append c,b.append d⟩
  rw [List.length_append,p,q] at u
  exact u

theorem splitWord (p : z.Sublist (x++y)) :
    ∃ a b, z=a++b ∧ a.Sublist x ∧ b.Sublist y := List.sublist_append_iff.mp p

theorem splitCost (t x y : Word) :
    ∃ s r, t=s++r ∧ score t (x++y)=score s x+score r y := by
  obtain ⟨z,⟨a,b⟩,e⟩ := achieve t (x++y)
  obtain ⟨u,v,rfl,p,q⟩ := splitWord b
  obtain ⟨s,r,rfl,l,h⟩ := List.append_sublist_iff.mp a
  have := bound _ _ _ ⟨l,p⟩
  have f := bound _ _ _ ⟨h,q⟩
  have := join s r x y
  rw [List.length_append] at e
  exact ⟨s,r,rfl,by omega⟩

theorem cap (t x y : Word) : score t (x++y)≤score t x+score t y := by
  obtain ⟨s,r,rfl,e⟩ := splitCost t x y
  rw [e]
  exact Nat.add_le_add (mono (List.sublist_append_left ..) x) (mono (List.sublist_append_right ..) y)

#print axioms splitCost
end Alignment
end CutModel
