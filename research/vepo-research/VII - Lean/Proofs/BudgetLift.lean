import BudgetEntry
namespace Envelope
namespace HistoryCaps
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {B d k m i j n a b c x y z t : Nat}

def PureAt (I : Nat → Prop) (H G : Row) (d m : Nat) :=
  ∀ w, Over I w → 2 ≤ w.length → Fits d m w → Exact H G w

def SameAt (I : Nat → Prop) (H G : Row) (d m : Nat) :=
  ∀ E, Legal I E → Separate I H E → Separate I G E →
    ∀ w, Over (fun x => I x ∨ E.fresh x) w → Fits d m w → Same (Path E H) (Path E G) w

theorem improveTo (s : Separate I H E) (h : PureAt I H G d m)
    (l : 2 ≤ w.length) (t : Fits d m w) : Improves (Path E H) (Path E G) w := by
  intro i k a
  by_cases f : E.fresh i
  · exact ⟨i,k,freshSum s f a,.inr ⟨rfl,Nat.le_refl _⟩⟩
  obtain ⟨F,ls⟩ := coherent s f
  obtain ⟨u,b,o,lift,p,r⟩ := ls w k a
  obtain ⟨j,n,g⟩ := attain p
  have y := g.2 i b p
  have e := h _ o (by simpa) (image F t) j n
  exact ⟨j,_,lift G j n (e.mp g).1,by unfold Before at *;omega⟩

theorem picksTo (s : Separate I H E) (r : Separate I G E)
    (h : PureAt I H G d m) (t : Fits d m w) :
    ∀ i, Picks (Path E H) w i ↔ Picks (Path E G) w i := by
  have rev : PureAt I G H d m := fun v a b c i k => (h v a b c i k).symm
  intro i
  apply and_congr_right
  intro l
  exact exists_congr fun _ => ⟨transfer (improveTo s h l t) (improveTo r rev l t),
    transfer (improveTo r rev l t) (improveTo s h l t)⟩

theorem sufficesTo (e : Leaves.ReachEq I H G) (h : PureAt I H G d m) :
    SameAt I H G d m := by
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
  exact picksTo a b h (reduced t)

#print axioms improveTo
#print axioms sufficesTo
end HistoryCaps
end Envelope
