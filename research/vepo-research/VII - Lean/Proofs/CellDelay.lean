import WidthHistory
import Victory
namespace Envelope
namespace Cells
open Copies Winners
variable {H G A : Row} {I : Nat → Prop} {x j n B : Nat} {w : Word}

def Used (I : Nat → Prop) (H : Row) (x j : Nat) :=
  ∃ w, Over I w ∧ x ∈ w ∧ Picks H w j

theorem usedActive : Used I H x j ↔ Active I H x j := by
  unfold Used Active
  exact exists_congr fun _ => and_congr_right fun _ => and_comm

def Delay (I : Nat → Prop) (H G : Row) :=
  ∀ x, I x → ∀ j n, G x j n → ∃ m, H x j m ∧ m ≤ n

def Fixed (I : Nat → Prop) (H G : Row) :=
  ∀ x j, Used I H x j → G x j (dist H x j)

theorem visible (u : Used I H x j) : I x := by
  obtain ⟨_,o,m,_⟩ := u
  exact o _ m

theorem reached (u : Used I H x j) : Reach H x j := by
  obtain ⟨_,_,m,p⟩ := u
  exact ((pick p.1).mp p).1 x m

theorem invariant (t : Pure I H G) : Used I H x j ↔ Used I G x j := by
  unfold Used Picks
  exact exists_congr fun w => and_congr_right fun o => and_congr_right fun _ =>
    and_congr_right fun l => exists_congr fun n => t w o l j n

theorem delayed (d : Delay I H G) (o : Over I w) (s : Sum G w j n) :
    Sum H w j (cost H w j) ∧ cost H w j ≤ n ∧
    (cost H w j=n → ∀ x ∈ w, G x j (dist H x j)) := by
  induction w generalizing n with
  | nil => exact ⟨rfl,Nat.le_of_eq (Eq.symm s),by simp⟩
  | cons x w ih =>
    obtain ⟨a,b,t,v,rfl⟩ := s
    obtain ⟨m,u,l⟩ := d x (o x (by simp)) j a t
    obtain ⟨z,q⟩ := shortest (show Reach H x j from ⟨m,u⟩)
    have := q m u
    obtain ⟨r,p,f⟩ := ih (fun _ h => o _ (List.mem_cons_of_mem _ h)) v
    rw [show cost H (x::w) j = dist H x j + cost H w j from rfl]
    refine ⟨⟨_,_,z,r,rfl⟩,by omega,fun e => ?_⟩
    exact List.forall_mem_cons.mpr ⟨by rw [show dist H x j=a by omega];exact t,
      f (by omega)⟩

theorem necessary (d : Delay I H G) (t : Pure I H G) : Fixed I H G := by
  intro x j a
  obtain ⟨w,o,m,p⟩ := a
  have g := (t _ o p.1 _ _).mp (Residual.rawCost p)
  exact (delayed d o g.1).2.2 rfl x m

theorem forward (d : Delay I H G) (o : Over I w) : Improves G H w := by
  intro i n s
  obtain ⟨m,b,_⟩ := delayed d o s
  exact ⟨_,_,m,by unfold Before;omega⟩

theorem retained (h : ∀ x ∈ w, G x j (dist H x j)) : Sum G w j (cost H w j) := by
  induction w with
  | nil => rfl
  | cons x w ih =>
    exact ⟨_,_,h x (by simp),ih (fun _ m => h _ (List.mem_cons_of_mem _ m)),rfl⟩

theorem reverse (h : Fixed I H G) (o : Over I w) (l : 2≤w.length) : Improves H G w := by
  intro i n s
  obtain ⟨j,m,b⟩ := attain s
  have p : Picks H w j := ⟨l,m,b⟩
  exact ⟨j,_,retained (fun x e => h _ _ ⟨w,o,e,p⟩),(Residual.rawCost p).2 i n s⟩

theorem exact (d : Delay I H G) : Pure I H G ↔ Fixed I H G := by
  refine ⟨necessary d,fun f w o l i n => ?_⟩
  exact ⟨transfer (reverse f o l) (forward d o),transfer (forward d o) (reverse f o l)⟩

theorem history (a : Bound I H B) (b : Bound I G B) (d : Delay I H G) :
    Substitutable I H G ↔ Leaves.ReachEq I H G ∧ Fixed I H G := by
  rw [Duel.history a b,exact d]

#print axioms exact
#print axioms history
end Cells
end Envelope
