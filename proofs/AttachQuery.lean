import AttachTrials
namespace Envelope
namespace Attached
open Prune Leaves
variable {I : Nat → Prop} {H G : Row} {B s a x y c n k m T : Nat} {w : Word} {E : Extension}

def Slice (a : Nat) (w : Word) (s c : Nat) (q : Ask I B) :=
  ∀ J, Bound I J B →
    (answer (fun _ v => v) J q ↔ ∃ m, Best J (a::w) c m ∧ m≤s)

theorem query (h : Bound I H B) (ia : I a) (o : Over I w) (ne : w≠[])
    (lt : c<B) (s T : Nat) (bt : B≤T) :
    ∃ q : Ask I B, Late T q.extension ∧ Slice a w s c q := by
  let E := wired I T s a
  let v := test (T+s) s w
  have le : Legal I E := legal (raiseBound h bt) ia
  obtain ⟨k,u⟩ := le.1
  have r : Room I E T (k+T) := ⟨le,late,by omega,fun i f => by have := u i f;omega⟩
  have ov : Over (Vis I E) v :=
    fun i t => Or.inr (Or.inr ((sources (B:=T) (s:=s) (a:=a) o) i t).1)
  have l : 2≤v.length := by cases w <;> simp_all [v,test]
  have ok := allowed r (raiseBound h bt) ov live narrow l
  have ok' : Allowed I B (grow E (k+T) v) (tips (k+T) v) :=
    { ok with late := fun i t => Nat.le_trans bt (ok.late i t) }
  refine ⟨⟨_,_,ok',c,lt⟩,ok.late,fun J j => ?_⟩
  have jt := raiseBound j bt
  exact (picks r jt ov).trans (wiredThreshold jt ia o ne (Nat.lt_of_lt_of_le lt bt))

variable {R : FilterWord}
theorem sliceAnswer (h : Bound I H B) (u : Keeps R) {q : Ask I B} (p : Slice a w s c q) :
    answer R H q ↔ ∃ m, Best H (a::w) c m ∧ m≤s :=
  (inspect h u q).trans (p H h)

#print axioms query
end Attached
end Envelope
