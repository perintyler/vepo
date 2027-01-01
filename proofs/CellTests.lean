import CellSuite
namespace Envelope
namespace Cells
open Copies Winners
variable {H G A : Row} {I : Nat → Prop} {x j n B : Nat} {w : Word}
open Guarded Duel
variable {ids targets : Word} {T : Table} {q : Query}

def passes (I : Nat → Prop) (B : Nat) (G : Row) (e : Example) :=
  Picks (Path (tree I B e) G) (query B e) e.label

theorem calibrated (c : Correct q) (h : Valid H I T) (l : Listed I H ids targets)
    (a : Bound I H B) (b : Bound I G B) {e : Example} (m : e ∈ suite q T ids targets) :
    Legal I (tree I B e) ∧ Separate I H (tree I B e) ∧ Separate I G (tree I B e) ∧
    Prune.Narrow (tree I B e) 2 ∧ Over (tree I B e).fresh (query B e) ∧ passes I B H e := by
  obtain ⟨j,_,v⟩ := List.mem_filterMap.mp m
  obtain ⟨w,y,rfl⟩ := Option.map_eq_some_iff.mp v
  obtain ⟨o,t,_⟩ := returned c h l y
  have empty : Bound I (fun _ _ _ => False) B := ⟨a.visible,by simp⟩
  have z : Picks (joint H (fun _ _ _ => False)) w (2*j+1) := by
    refine ⟨t.1,_,strict.mpr ⟨Residual.rawCost t,fun i n s _ => ?_⟩⟩
    obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil w (by intro f;subst w;simp [Picks] at t)
    obtain ⟨_,v⟩ := common s x m
    exact v
  obtain ⟨g,u,_,r,p,f,_⟩ := exhibit h a empty o z
  exact ⟨g,u,apart b,r,p,f⟩

theorem length (q : Query) (T : Table) (ids targets : Word) :
    (suite q T ids targets).length ≤ targets.length := List.length_filterMap_le ..

theorem tests (c : Correct q) (h : Valid H I T) (l : Listed I H ids targets)
    (a : Bound I H B) (b : Bound I G B) (d : Delay I H G) :
    Substitutable I H G ↔ Leaves.ReachEq I H G ∧
      ∀ e ∈ suite q T ids targets, passes I B G e := by
  constructor
  · intro s
    refine ⟨((history a b d).mp s).1,fun e m => ?_⟩
    obtain ⟨u,v,w,_,o,f⟩ := calibrated c h l a b m
    exact ((s _ u v w _ (fun _ p => .inr (o _ p))).2.1 _).mp f
  rintro ⟨r,t⟩
  apply (history a b d).mpr
  refine ⟨r,?_⟩
  apply Classical.byContradiction
  intro z
  obtain ⟨e,m,_,_,_,_,_,_,g⟩ := complete c h l a b d z
  exact g (t e m)

#print axioms calibrated
#print axioms tests
end Cells
end Envelope
