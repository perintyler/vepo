import AttachJoint
namespace Envelope
namespace Routed
open Prune Leaves Attached
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

def Form (E : Extension) (B : Nat) := ∀ x, E.fresh x →
  (∃ y, E.parents x=[y]) ∨ ∃ y z, y<B ∧ B≤z ∧ E.parents x=[y,z]

theorem form (h : Bound I H B) (ia : I a) : Form (wired I B s a) B := by
  intro x f
  by_cases e : x≤B+s
  · exact .inl ⟨if x=B then a else x-1,by simp [wired,e]⟩
  by_cases d : x≤B+s+s
  · exact .inl ⟨x-1,by simp [wired,e,probe,d,show x≠B+s by omega]⟩
  by_cases u : x=B+s+s+1
  · exact .inr ⟨a,B+s+s,h.visible _ ia,by omega,
      by simp only [wired,ite_eq_right e,probe,ite_eq_right (show x≠B+s by omega),ite_eq_right d,ite_eq_left u]⟩
  obtain ⟨i,t,rfl⟩ := (f.resolve_left (by omega)).resolve_left (by omega)
  exact .inr ⟨i,B+s,h.visible _ t,by omega,
    by simp [wired,e,probe,d,u,show tailID (B+s) s i≠B+s by omega];simp [tailID]⟩

def entry (E : Extension) (B x : Nat) := E.fresh x ∧ ∃ y ∈ E.parents x, y<B

def stepID (B K x y : Nat) := if y<B then K+x else y

def route (E : Extension) (B K : Nat) : Extension where
  fresh z := E.fresh z ∨ ∃ x, entry E B x ∧ z=K+x
  parents z := if z<K then (E.parents z).map (stepID B K z)
    else (E.parents (z-K)).filter (fun y => decide (y<B))

theorem ordinary (r : Room I E B K) (f : E.fresh x) :
    (route E B K).parents x=(E.parents x).map (stepID B K x) := by
  simp [route,r.space _ f]

theorem relay : y ∈ (route E B K).parents (K+x) ↔ y ∈ E.parents x ∧ y<B := by
  simp [route,show ¬K+x<K by omega]

theorem lateRoute (r : Room I E B K) : Late B (route E B K) := by
  rintro z (f|⟨x,_,rfl⟩)
  · exact r.late z f
  have := r.below;omega

theorem sides (r : Room I E B K) (h : Bound I H B)
    (f : E.fresh x) (m : y∈E.parents x) : (I y ∧ y<B) ∨ (E.fresh y ∧ B≤y) := by
  rcases oldParent r f m with v|v
  · exact Or.inl ⟨v,h.visible _ v⟩
  exact Or.inr ⟨v,r.late _ v⟩

#print axioms form
end Routed
end Envelope
