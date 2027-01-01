import BranchRead
namespace Envelope
namespace HistoryBranchLimit
open HistoryBranchOne HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}
variable {U : Extension} {d : Nat}

variable {I : Nat → Prop} {H G : Row}

theorem reductions (r : Leaves.ReachEq I H G)
    (h : Separate I H U) (g : Separate I G U)
    (o : Over (fun x => I x ∨ U.fresh x) w) :
    maxima (Path U H) w=maxima (Path U G) w := by
  apply List.filter_congr
  intro y hy
  have z := o y (List.mem_eraseDups.mp hy)
  have q : ∀ x, Reach (Path U H) x y ↔ Reach (Path U G) x y :=
    fun _ => ⟨Leaves.pass h (fun a b u v => (r a b u v).mp) z,
      Leaves.pass g (fun a b u v => (r a b u v).mpr) z⟩
  apply Bool.eq_iff_iff.mpr
  simp only [decide_eq_true_eq,q]

theorem unary (r : Leaves.ReachEq I H G)
    (p : ∀ v, Over I v → ∀ c, Picks H v c ↔ Picks G v c)
    (h : Separate I H U) (g : Separate I G U) (u : Prune.Narrow U 1)
    (o : Over (fun x => I x ∨ U.fresh x) w) : Same (Path U H) (Path U G) w := by
  have e := reductions r h g o
  have a (v : Word) (i : Nat) : Picks (Path U H) v i ↔ Picks (Path U G) v i :=
    ⟨HistorySharp.liftPick u h g (fun x _ z _ => (p x z i).mp),
     HistorySharp.liftPick u g h (fun x _ z _ => (p x z i).mpr)⟩
  exact ⟨e,a w,by rw [e];exact a _⟩

theorem family (h : Separate (visible n) (graph s).row U)
    (g : Separate (visible n) (graph t).row U) (u : Prune.Narrow U 1)
    (o : Over (fun x => visible n x ∨ U.fresh x) w) :
    Same (Path U (graph s).row) (Path U (graph t).row) w :=
  unary (fun x y _ _ => reaches s t x y) (fun v _ => old s t v) h g u o

#print axioms reductions
#print axioms unary
#print axioms family
end HistoryBranchLimit
end Envelope
