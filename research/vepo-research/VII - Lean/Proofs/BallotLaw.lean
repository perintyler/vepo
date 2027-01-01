import BallotProbe
namespace Envelope
namespace Ballot
open Prune Leaves Attached Routed
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

variable {p t : Policy I B} {A : Valid I B → Prop}

def On (p t : Policy I B) (A : Valid I B → Prop) (H G : Row) :=
  ∀ q, A q → (sees p H q ↔ sees t G q)

def Neutral (q : Valid I B) :=
  ∀ J, Bound I J B → ∀ p t : Policy I B, sees p J q ↔ sees t J q

def Enough (A : Valid I B → Prop) :=
  ∃ T, ∀ q : Valid I B, Neutral q → Late T q.val.extension → A q

theorem recover (h : Bound I H B) (g : Bound I G B) (d : Enough A)
    (e : On p t A H G) (ia : I a) (o : Over I w) (v : Best H (a::w) c n) :
    Best G (a::w) c n := by
  obtain ⟨T,u⟩ := d
  have b : c<B := by
    obtain ⟨_,_,f,_,_⟩ := v.1
    exact (h.row _ _ _ f).2
  have cuts : ∀ m, (∃ k, Best H (a::w) c k ∧ k≤m) ↔ (∃ k, Best G (a::w) c k ∧ k≤m) := by
    intro m
    obtain ⟨q,l,z⟩ := query h ia o b m (T+B) (by omega)
    have y : Neutral q := fun J j p t => (z J j p).trans (z J j t).symm
    exact (z H h p).symm.trans ((e q (u q y (fun i f => Nat.le_trans (by omega) (l i f)))).trans
      (z G g t))
  obtain ⟨m,y,j⟩ := (cuts n).mp ⟨_,v,Nat.le_refl _⟩
  obtain ⟨k,x,f⟩ := (cuts m).mpr ⟨_,y,Nat.le_refl _⟩
  have := (unique v x).2
  rwa [show n=m by omega]

theorem reconstruct (h : Bound I H B) (g : Bound I G B) (d : Enough A)
    (e : On p t A H G) : Pure I H G := by
  intro w o l c n
  cases w with
  | nil => simp at l
  | cons a w =>
    have ia := o a List.mem_cons_self
    have ow : Over I w := fun x t => o x (List.mem_cons_of_mem _ t)
    exact ⟨recover h g d e ia ow,
      recover (p:=t) (t:=p) g h d (fun q a => (e q a).symm) ia ow⟩

theorem independent (h : Bound I H B) (g : Bound I G B) (p t : Policy I B) :
    agrees p t H G ↔ Pure I H G ∧ Compatible p t H := by
  have d : Enough (fun _ : Valid I B => True) := ⟨0,fun _ _ _ => trivial⟩
  constructor
  · intro a
    have e := reconstruct (p:=p) (t:=t) h g d (fun q _ => a q)
    exact ⟨e,(agreement h g p t e).mp a⟩
  exact fun a => (agreement h g p t a.1).mpr a.2

theorem common (h : Bound I H B) (g : Bound I G B) (p : Policy I B) :
    agrees p p H G ↔ Pure I H G :=
  (independent h g p p).trans (and_iff_left (fun _ _ _ => Iff.rfl))

theorem history (h : Bound I H B) (g : Bound I G B) (p : Policy I B)
    (rh : UnitRows I H) (rg : UnitRows I G) :
    agrees p p H G ↔ Substitutable I H G := by
  rw [common h g,full h g rh rg]

#print axioms independent
#print axioms history
end Ballot
end Envelope
