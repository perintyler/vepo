import RelayPath
namespace Envelope
namespace Routed
open Prune Leaves Attached
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

def Clean (E : Extension) (H : Row) :=
  ∀ i, E.fresh i → (E.parents i).Nodup ∧
    ∀ y ∈ E.parents i, ∀ z ∈ E.parents i, y≠z → ¬ Reach (Path E H) y z

theorem monoRank (r : Room I E B K) (h : Bound I H B)
    {rank : Nat → Nat}
    (t : ∀ x, E.fresh x → ∀ y ∈ E.parents x, I y ∨ (E.fresh y ∧ rank y<rank x))
    (d : E.fresh c) (p : Path E H x c n) : rank c≤rank x := by
  induction p with
  | old v => exact False.elim ((sep h r.late).2 _ _ _ v |>.2 d)
  | self _ => exact Nat.le_refl _
  | step f m v ih =>
    rcases t _ f _ m with u|⟨_,b⟩
    · exact False.elim (((sep h r.late).2 _ _ _ ((fromOld (sep h r.late) u).mp v)).2 d)
    exact Nat.le_trans (ih d) (Nat.le_of_lt b)

theorem apartSiblings (r : Room I E B K) (h : Bound I H B) (e : entry E B x)
    (v : E.fresh z) (m : z∈E.parents x) :
    ¬ Reach (Path (route E B K) H) (K+x) z ∧
    ¬ Reach (Path (route E B K) H) z (K+x) := by
  have u := r.space _ v
  have l := r.late _ v
  constructor
  · rintro ⟨_,p⟩
    rcases belowRelay r h e p with b|b <;> omega
  rintro ⟨_,p⟩
  rcases strip r h v p with ⟨_,a,_⟩|⟨i,k,_,a,b,_⟩
  · have := limit r h a;omega
  obtain ⟨rank,t⟩ := r.legal.2
  have y := (t x e.1 z m).resolve_left (fun j => (sep h r.late).1 _ j v)
  have q := monoRank r h t e.1 (show Path E H z x k by rwa [show x=i by omega])
  omega

theorem clean (r : Room I E B K) (h : Bound I H B) (j : Form E B) :
    Clean (route E B K) H := by
  rintro x (f|⟨i,e,rfl⟩)
  · rw [ordinary r f]
    rcases j _ f with ⟨y,t⟩|⟨y,z,l,b,t⟩
    · simp [t]
    have a : z∈E.parents x := by simp [t]
    have v := ((sides r h f a).resolve_left (by intro d;omega)).1
    have e : entry E B x := ⟨f,y,by simp [t],l⟩
    obtain ⟨left,right⟩ := apartSiblings r h e v a
    have u := r.space _ v
    simp only [t,List.map_cons,List.map_nil,stepID,ite_eq_left l,
      ite_eq_right (Nat.not_lt_of_ge b)]
    refine ⟨by simp;omega,?_⟩
    simp only [List.forall_mem_cons,List.not_mem_nil,false_implies,forall_const,and_true]
    grind
  obtain ⟨y,p⟩ := entryOne (K:=K) j e
  simp [p]

#print axioms clean
end Routed
end Envelope
