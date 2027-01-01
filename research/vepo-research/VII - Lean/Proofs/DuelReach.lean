import DuelProbe
namespace Envelope
namespace Duel
open Winners Copies
variable {H G : Row} {I : Nat → Prop} {w ids left right : Word} {T U : Table}
  {B i j x y c n : Nat}

open Leaves Prune

def ReachWitness (I : Nat → Prop) (B : Nat) (H G : Row) (x y : Nat) :=
  let E := bud B x
  Legal I E ∧ Separate I H E ∧ Separate I G E ∧
    Narrow E 1 ∧ Over (Vis I E) [B,y] ∧
    maxima (Path E H) [B,y] ≠ maxima (Path E G) [B,y]

theorem exposeReach (h : Bound I H B) (g : Bound I G B) (ix : I x) (iy : I y)
    (diff : ¬ (Reach H x y ↔ Reach G x y)) : ReachWitness I B H G x y := by
  classical
  have l : Legal I (bud B x) := legalGrow (baseRoom I B) (by simp [Over,Vis,ix])
  have a : Late B (bud B x) := lateGrow (baseRoom I B)
  refine ⟨l,sep h a,sep g a,narrowGrow (baseRoom I B) (fun _ m => False.elim m)
    (Nat.le_refl _),by simp [Over,Vis,bud,grow,iy],?_⟩
  rw [cut h ix iy,cut g ix iy]
  split <;> split <;> simp_all

theorem reach (h : Bound I H B) (g : Bound I G B)
    (s : Substitutable I H G) : ReachEq I H G := by
  intro x y ix iy
  apply Classical.byContradiction
  intro no
  obtain ⟨l,a,b,_,o,e⟩ := exposeReach h g ix iy no
  exact e (s _ l a b _ o).1

theorem combine (r : ReachEq I H G) (t : Trials I H G) : Substitutable I H G := by
  intro E l a b w o
  have m : maxima (Path E H) w = maxima (Path E G) w := by
    apply List.filter_congr
    intro y hy
    have v := o y (List.mem_eraseDups.mp hy)
    have eq : ∀ x, Reach (Path E H) x y ↔ Reach (Path E G) x y :=
      fun _ => ⟨pass a (fun x y ix iy => (r x y ix iy).mp) v,
        pass b (fun x y ix iy => (r x y ix iy).mpr) v⟩
    apply Bool.eq_iff_iff.mpr
    simp only [decide_eq_true_eq,eq]
  refine ⟨m,t E l a b w o,?_⟩
  rw [m]
  exact t E l a b _ (fun x p => o x (List.mem_eraseDups.mp (List.mem_filter.mp p).1))

theorem history (h : Bound I H B) (g : Bound I G B) :
    Substitutable I H G ↔ ReachEq I H G ∧ Pure I H G := by
  rw [← equivalence h g]
  exact ⟨fun s => ⟨reach h g s,fun E l a b w o => (s E l a b w o).2.1⟩,
    fun p => combine p.1 p.2⟩

#print axioms exposeReach
#print axioms history
end Duel
end Envelope
