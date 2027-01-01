import BriefData
namespace Envelope
namespace Length
open Copies
variable {I : Nat → Prop} {H G : Row} {E : Extension} {B d k m i j n : Nat} {w : Word}

def ExactTo (I : Nat → Prop) (H G : Row) (m : Nat) :=
  ∀ w, Over I w → 2 ≤ w.length → w.length ≤ m → Exact H G w

def SameTo (I : Nat → Prop) (H G : Row) (m : Nat) :=
  ∀ E, Legal I E → Separate I H E → Separate I G E →
    ∀ w, Over (fun x => I x ∨ E.fresh x) w → w.length ≤ m → Same (Path E H) (Path E G) w

theorem improveTo (s : Separate I H E) (h : ExactTo I H G m)
    (l : 2 ≤ w.length) (t : w.length ≤ m) : Improves (Path E H) (Path E G) w := by
  intro i k a
  by_cases f : E.fresh i
  · exact ⟨i,k,freshSum s f a,.inr ⟨rfl,Nat.le_refl _⟩⟩
  obtain ⟨v,u,b,o,q,lift,p,rfl⟩ := splitSum s f a
  obtain ⟨j,n,g⟩ := attain p
  have y := g.2 i b p
  have e := h v o (by omega) (by omega) j n
  exact ⟨j,_,lift G j n (e.mp g).1,by unfold Before at *;omega⟩

theorem picksTo (s : Separate I H E) (r : Separate I G E)
    (h : ExactTo I H G m) (t : w.length ≤ m) :
    ∀ i, Picks (Path E H) w i ↔ Picks (Path E G) w i := by
  have rev : ExactTo I G H m := fun v a b c i k => (h v a b c i k).symm
  intro i
  apply and_congr_right
  intro l
  exact exists_congr fun _ => ⟨transfer (improveTo s h l t) (improveTo r rev l t),
    transfer (improveTo r rev l t) (improveTo s h l t)⟩

theorem sufficesTo (e : Leaves.ReachEq I H G) (h : ExactTo I H G m) :
    SameTo I H G m := by
  intro E _ a b v o t
  have f : maxima (Path E H) v = maxima (Path E G) v := by
    apply List.filter_congr
    intro y hy
    have z := o y (List.mem_eraseDups.mp hy)
    have q : ∀ x, Reach (Path E H) x y ↔ Reach (Path E G) x y :=
      fun _ => ⟨Leaves.pass a (fun x y u w => (e x y u w).mp) z,
        Leaves.pass b (fun x y u w => (e x y u w).mpr) z⟩
    apply Bool.eq_iff_iff.mpr
    simp only [decide_eq_true_eq,q]
  refine ⟨f,picksTo a b h t,?_⟩
  rw [f]
  exact picksTo a b h (Nat.le_trans (Nat.le_trans List.filter_sublist.length_le
    (MaxKey.dedupSub v).length_le) t)

#print axioms sufficesTo
end Length
end Envelope
