import BallotStrict
namespace Envelope
namespace Ballot
open Prune Leaves Attached Routed
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

theorem query (h : Bound I H B) (ia : I a) (o : Over I w)
    (lt : c<B) (m T : Nat) (bt : B≤T) :
    ∃ q : Valid I B, Late T q.val.extension ∧ ∀ J, Bound I J B → ∀ p : Policy I B,
      (sees p J q ↔ ∃ n, Best J (a::w) c n ∧ n≤m) := by
  let s := cutoff m w
  let W := wired I T s a
  let v := batch T s (twiceTail a w)
  have ht := raiseBound h bt
  have le : Legal I W := Attached.legal ht ia
  obtain ⟨k,u⟩ := le.1
  let K := k+T
  have r : Room I W T K := ⟨le,Attached.late,by unfold K;omega,
    fun i f => by have := u i f;unfold K;omega⟩
  let F := route W T K
  have j : Form W T := form ht ia
  have ot : Over I (twiceTail a w) := by
    intro x d
    simp only [twiceTail,List.mem_append,List.mem_cons] at d
    rcases d with t|rfl|t
    · exact o x t
    · exact ia
    exact o x t
  have ov : Over (Vis I F) v := fun i t => .inr (.inl (inputs ot i t))
  have l : 2≤v.length := by simp [v,test,twiceTail];omega
  have rr := routeRoom r ht
  have d := liveCap r j
  have ok := allowed rr ht ov d.1 d.2 l
  have ok' : Allowed I B (grow F (K+K) v) (tips (K+K) v) :=
    { ok with late := fun i t => Nat.le_trans bt (ok.late i t) }
  have safe : Safe (⟨_,_,ok',c,lt⟩ : Ask I B) := by
    intro J g
    have gt := raiseBound g bt
    exact cleanGrow rr gt (clean r gt j)
  let q : Valid I B := ⟨_,safe⟩
  refine ⟨q,ok.late,fun J g p => ?_⟩
  have gt := raiseBound g bt
  exact (clone rr gt ov l (p q)).trans (strictCut r g bt ia o lt (p q) rfl)

#print axioms query
end Ballot
end Envelope
