import PlanDecode
namespace Envelope
namespace ForkPlan
open RankedFork OrderedDepth AuditWalk Leaves
variable {ids xs : Word} {a b i j x y c n m B d k e T : Nat}

open Transcript EmitGraph
variable {t : PlanTree} {q : Ask} {p : Packet}

variable {r : Recipe}

theorem faithful (h : Below (visible ids) B) (v : Valid ids B r) (u : B≤T)
    (w : World (visible ids) B i) (f : Policies (visible ids) B) :
    reply ids B i (emit r T)=bit f i (request h v u) := by
  obtain ⟨a,b⟩ := printedLaw h w v u
  have z := (replayLaw a WalkLayers.yes).trans b
  rw [Bool.eq_iff_iff,RankedFork.read h]
  change (WalkLayers.verify _ _).getD false=true ↔ Picks (Path (extension r T) (row (visible ids) B i)) (inputs r T) r.target
  rw [←z]
  change (WalkLayers.verify (graph ids B i) (emit r T)).getD false=true ↔
    WalkLayers.verify (graph ids B i) (emit r T)=some true
  cases WalkLayers.verify (graph ids B i) (emit r T) <;> simp

theorem liftTree (h : Below (visible ids) B) (u : B≤T) (s : Safe ids B T t) :
    ∃ z : Strategy (visible ids) B, Rising T z ∧
    ∀ i, World (visible ids) B i → ∀ f : Policies (visible ids) B, ∀ e k,
      Retry.Robust (reply ids B i) i t e k → Retry.Robust (bit f i) i z e k := by
  induction t generalizing T with
  | stop x => exact ⟨.stop x,trivial,by intros;assumption⟩
  | ask p next ih =>
    obtain ⟨⟨r,v,rfl⟩,w⟩ := s
    have a := fun b => ih b (by omega : B≤T+7) (w b)
    let more := fun b => Classical.choose (a b)
    have g := fun b => Classical.choose_spec (a b)
    have l := range h v u
    refine ⟨.ask (request h v u) more,⟨l.1,T+7,by omega,l.2,fun b => (g b).1⟩,?_⟩
    intro i d f e k ok
    cases k with
    | zero => exact False.elim ok
    | succ k =>
      rw [Retry.Robust] at ok ⊢
      rw [faithful h v u d f] at ok
      exact ⟨(g _).2 i d f _ _ ok.1,fun p => (g _).2 i d f _ _ (ok.2 p)⟩

theorem minimum (h : Below (visible ids) B) (m : Many (visible ids))
    (l : Listed (visible ids) B xs) (d : xs.Nodup) (e T k : Nat) :
    (∃ t, Safe ids B (max B T) t ∧ ∀ i∈xs, Retry.Robust (reply ids B i) i t e k)
      ↔ trials ids xs e≤k := by
  constructor
  · rintro ⟨t,s,b⟩
    obtain ⟨z,_,g⟩ := liftTree h (Nat.le_max_left ..) s
    let f : Policies (visible ids) B := fun _ => Ballot.lead _ _
    exact forced h l d f ⟨z,fun _ v => g _ (l _ v) _ _ _ (b _ v)⟩
  intro b
  exact ⟨buildPlan ids B k xs (max B T),safePlan h m l,fun _ r =>
    decode h m l d (Nat.le_max_left ..) r ((same d).mpr ((cost d).mp b))⟩

#print axioms faithful
#print axioms liftTree
#print axioms minimum
end ForkPlan
end Envelope
