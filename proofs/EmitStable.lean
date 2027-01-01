import EmitPacket
namespace Envelope
namespace EmitGraph
open AuditWalk Leaves
variable {es gs lo hi : Edges} {ids w : Word} {E : Extension} {x y z n c a K T B s : Nat} {H : Row}

open Attached Routed Ballot Conformance
variable {r : Test}

def Implements (ids : Word) (T B : Nat) (r : Test) (p : Packet) :=
  ∃ q : Stable (visible ids) B, Later T q ∧ Prints q.val.val.extension (edges p) ∧
    p.inputs=q.val.val.word ∧ p.target=q.val.val.target ∧
    ∀ J, Bound (visible ids) J B → ∀ policy : Policy (visible ids) B,
      sees policy J q.val ↔ Pass J r

theorem compileWord (h : Bound (visible ids) H B) (bt : B≤T) (ia : a∈ids)
    (o : Over (visible ids) w) (lt : c<B) (m : Nat) :
    Implements ids T B ⟨a::w,c,m⟩ (render ids T ⟨a::w,c,m⟩) := by
  let s := cutoff m w
  let W := wired (visible ids) T s a
  let v := Routed.batch T s (twiceTail a w)
  have ht := raiseBound h bt
  let K := cap T s
  have d : Room (visible ids) W T K := space ht ia
  let F := route W T K
  have j : Form W T := form ht ia
  have ot : Over (visible ids) (twiceTail a w) := by
    intro x u
    simp only [twiceTail,List.mem_append,List.mem_cons] at u
    rcases u with t|rfl|t
    · exact o x t
    · exact ia
    exact o x t
  have ov : Over (Vis (visible ids) F) v := fun i t => .inr (.inl (inputs ot i t))
  have l : 2≤v.length := by simp [v,test,twiceTail];omega
  have rr := routeRoom d ht
  have u := liveCap d j
  have ok := allowed rr ht ov u.1 u.2 l
  have ok' : Allowed (visible ids) B (grow F (K+K) v) (tips (K+K) v) :=
    { ok with late := fun i t => Nat.le_trans bt (ok.late i t) }
  have safe : Safe (⟨_,_,ok',c,lt⟩ : Ask (visible ids) B) := by
    intro J g
    have gt := raiseBound g bt
    exact cleanGrow rr gt (clean d gt j)
  let q : Valid (visible ids) B := ⟨_,safe⟩
  have law : ∀ J, Bound (visible ids) J B → ∀ p : Policy (visible ids) B,
      sees p J q ↔ Pass J ⟨a::w,c,m⟩ := by
    intro J g p
    exact (clone rr (raiseBound g bt) ov l (p q)).trans (strictCut d g bt ia o lt (p q) rfl)
  exact ⟨⟨q,fun J b p t => (law J b p).trans (law J b t).symm⟩,
    ok.late,printed,rfl,rfl,law⟩

theorem compiler (h : Bound (visible ids) H B) (bt : B≤T)
    (v : Reference (visible ids) H r) : Implements ids T B r (render ids T r) := by
  obtain ⟨o,l,p⟩ := v
  cases r with
  | mk w c m =>
    cases w with
    | nil => simp at l
    | cons a w =>
      obtain ⟨_,_,u,_,_⟩ := p.1
      exact compileWord h bt (o a List.mem_cons_self)
        (fun _ t => o _ (List.mem_cons_of_mem _ t)) (h.row _ _ _ u).2 m

#print axioms compiler
end EmitGraph
end Envelope
