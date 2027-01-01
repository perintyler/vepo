import PlanPacket
namespace Envelope
namespace ForkPlan
open RankedFork OrderedDepth AuditWalk Leaves
variable {ids xs : Word} {a b i j x y c n m B d k e T : Nat}

open EmitGraph
variable {r : Recipe} {q : Ask}

theorem printedLaw (h : Below (visible ids) B) (z : World (visible ids) B i)
    (v : Valid ids B r) (u : B≤T) :
    Unreduced (graph ids B i) (emit r T) ∧
    (Accepts (graph ids B i) (emit r T) ↔
      Picks (Path (extension r T) (row (visible ids) B i)) (inputs r T) r.target) := by
  have t := (request h v u).val.val.good
  have b : Bound (visible ids) (expose ids (graph ids B i)) B := by
    rw [model z];exact bounded h
  have o : Over (Vis (visible ids) (extension r T)) (inputs r T) :=
    fun _ m => .inr (t.tips _ m).1
  have a := matching h z v u
  refine ⟨(sameMaxima a o).trans (Attached.fixed b t),?_⟩
  rw [←model z]
  exact and_congr Iff.rfl (exists_congr (fun _ => exactScore a o _ _))

theorem check (h : Below (visible ids) B) (m : Many (visible ids))
    (l : Listed (visible ids) B xs) (g : q∈options ids xs) (u : B≤T)
    (v : World (visible ids) B i) :
    WalkLayers.verify (graph ids B i) (emit (compile ids B q) T)=some (test q i) := by
  obtain ⟨a,b⟩ := printedLaw h v (valid h m l g) u
  have w := (replayLaw a WalkLayers.yes).trans (b.trans (column h m l g u v))
  cases e : WalkLayers.verify (graph ids B i) (emit (compile ids B q) T) with
  | none => exact (WalkLayers.noReject e).elim
  | some x =>
    apply congrArg some
    rw [Bool.eq_iff_iff,←w]
    change x=true ↔ WalkLayers.verify _ _=some true
    rw [e,Option.some.injEq]

#print axioms printedLaw
#print axioms check
end ForkPlan
end Envelope
