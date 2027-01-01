import RelayGraph
namespace Envelope
namespace Routed
open Prune Leaves Attached
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

theorem legalRoute (r : Room I E B K) (h : Bound I H B) :
    Legal I (route E B K) := by
  obtain ⟨rank,t⟩ := r.legal.2
  refine ⟨⟨K+K,?_⟩,fun i => if i<K then rank i+1 else 0,?_⟩
  · rintro i (u|⟨z,v,rfl⟩)
    · have := r.space _ u;omega
    have := r.space _ v.1;omega
  rintro i (u|⟨z,v,rfl⟩) j b
  · rw [ordinary r u] at b
    obtain ⟨y,m,rfl⟩ := List.mem_map.mp b
    rcases t i u y m with f|⟨f,g⟩
    · have l := h.visible _ f
      simp only [stepID,ite_eq_left l]
      exact .inr ⟨.inr ⟨i,⟨u,y,m,l⟩,rfl⟩,by simp [r.space _ u,show ¬K+i<K by omega]⟩
    have l := Nat.not_lt_of_ge (r.late _ f)
    simp only [stepID,ite_eq_right l]
    exact .inr ⟨.inl f,by simpa [r.space _ u,r.space _ f] using g⟩
  obtain ⟨m,l⟩ := relay.mp b
  exact .inl (((sides r h v.1 m).resolve_right (by intro e;omega)).1)

theorem entryOne (j : Form E B) (e : entry E B x) :
    ∃ y, (route E B K).parents (K+x)=[y] := by
  obtain ⟨f,y,m,l⟩ := e
  rcases j _ f with ⟨z,t⟩|⟨z,u,b,d,t⟩
  · rw [t,List.mem_singleton] at m
    subst z
    exact ⟨y,by simp [route,show ¬K+x<K by omega,t,l]⟩
  exact ⟨z,by simp [route,show ¬K+x<K by omega,t,b,Nat.not_lt_of_ge d]⟩

theorem liveCap (r : Room I E B K) (j : Form E B) :
    Live (route E B K) ∧ Narrow (route E B K) 2 := by
  have u : ∀ i, (route E B K).fresh i →
      1≤((route E B K).parents i).length ∧ ((route E B K).parents i).length≤2 := by
    rintro i (f|⟨z,e,rfl⟩)
    · rw [ordinary r f,List.length_map]
      rcases j _ f with ⟨_,t⟩|⟨_,_,_,_,t⟩ <;> simp [t]
    obtain ⟨y,t⟩ := entryOne (K:=K) j e
    simp [t]
  exact ⟨fun i f p => by have := (u i f).1; simp [p] at this,fun i f => (u i f).2⟩

#print axioms legalRoute
end Routed
end Envelope
