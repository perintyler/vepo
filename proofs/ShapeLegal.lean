import ShapeWires
namespace Envelope
namespace HistoryShape
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {F f D : Nat → Nat} {P : Nat → Bool} {B d k m i j n a b c x y z t : Nat}

open HistoryCaps

theorem spareFresh (p : z∈spare w v B k) :
    (wire w v B k a F D).fresh z ∧ (wire w v B k a F D).parents z=[] := by
  obtain ⟨i,t,r,rfl⟩ := spareMem.mp p
  exact ⟨.inr ⟨i,t,rfl⟩,by rw [connect,ite_eq_right r]⟩

theorem lawfulWire (o : Over I (v.map F)) : Legal I (wire w v B k a F D) := by
  constructor
  · refine ⟨B+2*k+2+w.sum,fun z f => ?_⟩
    rcases f with e|⟨i,t,rfl⟩
    · omega
    have := limit t
    unfold tip;omega
  refine ⟨fun z => if z∈spare w v B k then 0 else z+1,?_⟩
  rintro z (⟨l,u⟩|⟨i,t,rfl⟩) y p
  · simp only [wire,rails,ite_eq_left u] at p
    split at p
    · simp at p
    obtain rfl := List.mem_singleton.mp p
    simp only [ite_eq_right (low u)]
    right
    split <;> refine ⟨.inl (by omega),?_⟩ <;> split <;> omega
  rw [connect] at p
  split at p
  · rename_i r
    simp only [ite_eq_right (kept r)]
    rcases List.mem_cons.mp p with rfl|p
    · exact .inl (o _ (List.mem_map_of_mem r))
    rcases List.mem_cons.mp p with rfl|p
    · have b := railRange (B:=B) (b':=decide (i=a)) (Nat.min_le_left k (D i))
      right
      refine ⟨.inl b,?_⟩
      unfold tip
      split <;> omega
    split at p
    · exact .inr ⟨(spareFresh p).1,by rw [ite_eq_left p];omega⟩
    simp at p
  simp at p

#print axioms lawfulWire
end HistoryShape
end Envelope
