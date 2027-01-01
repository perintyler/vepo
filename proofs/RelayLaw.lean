import RelayLater
namespace Envelope
namespace Routed
open Prune Leaves Attached
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

theorem query (h : Bound I H B) (ia : I a) (o : Over I w) (ne : w≠[])
    (lt : c<B) (m T : Nat) (bt : B≤T) :
    ∃ q : Ask I B, Safe q ∧ Late T q.extension ∧ Slice a w m c q := by
  let s := m+(w.length+1)
  let W := wired I T s a
  let v := batch T s w
  have ht := raiseBound h bt
  have le : Legal I W := Attached.legal ht ia
  obtain ⟨k,u⟩ := le.1
  let K := k+T
  have r : Room I W T K := ⟨le,Attached.late,by unfold K;omega,
    fun i f => by have := u i f;unfold K;omega⟩
  let F := route W T K
  have j : Form W T := form ht ia
  have ov : Over (Vis I F) v := fun i t => .inr (.inl (inputs o i t))
  have l : 2≤v.length := by cases w <;> simp_all [v,test]
  have rr := routeRoom r ht
  have d := liveCap r j
  have ok := allowed rr ht ov d.1 d.2 l
  have ok' : Allowed I B (grow F (K+K) v) (tips (K+K) v) :=
    { ok with late := fun i t => Nat.le_trans bt (ok.late i t) }
  refine ⟨⟨_,_,ok',c,lt⟩,fun J g => ?_,ok.late,fun J g => ?_⟩
  · have gt := raiseBound g bt
    exact cleanGrow rr gt (clean r gt j)
  have gt := raiseBound g bt
  exact (picks rr gt ov).trans (threshold r gt ia o ne (Nat.lt_of_lt_of_le lt bt) rfl)

variable {R : FilterWord} {A : Ask I B → Prop}
theorem cover (h : Bound I H B) (d : Eventual A) :
    Covers (fun q => Safe q ∧ A q) H := by
  obtain ⟨T,t⟩ := d
  intro a w c n ia o ne z
  obtain ⟨_,_,p,_,_⟩ := z.1
  obtain ⟨q,y,l,b⟩ := query h ia o ne (h.row _ _ _ p).2 n (T+B) (by omega)
  exact ⟨q,⟨y,t q (fun i f => Nat.le_trans (Nat.le_add_right T B) (l i f))⟩,b⟩

theorem pure (h : Bound I H B) (g : Bound I G B) (u : Keeps R) (d : Eventual A) :
    TestsOn R (fun q => Safe q ∧ A q) H G ↔ Pure I H G :=
  partialLaw h g u (cover h d) (cover g d)

theorem history (h : Bound I H B) (g : Bound I G B) (u : Keeps R)
    (rh : UnitRows I H) (rg : UnitRows I G) :
    Substitutable I H G ↔ TestsOn (I:=I) (B:=B) R Safe H G := by
  rw [full h g rh rg]
  have e : Eventual (fun _ : Ask I B => True) := ⟨0,fun _ _ => trivial⟩
  simpa only [and_true] using (pure h g u e).symm

#print axioms query
#print axioms history
end Routed
end Envelope
