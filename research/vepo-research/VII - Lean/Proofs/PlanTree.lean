import PlanGraph
namespace Envelope
namespace ForkPlan
open RankedFork OrderedDepth AuditWalk Leaves
variable {ids xs : Word} {a b i j x y c n m B d k e T : Nat}

open Transcript EmitGraph
abbrev PlanTree := Tree Packet (Option Bool) Nat

def keep (xs : Word) (q : Ask) : Option Bool → Word
  | none => xs
  | some v => after xs q v

def buildPlan (ids : Word) (B : Nat) : Nat → Word → Nat → PlanTree
  | 0,xs,_ => .stop (xs.headD 0)
  | k+1,xs,T =>
    if xs.length≤1 then .stop (xs.headD 0) else
    match pick ids xs with
    | none => .stop 0
    | some q => .ask (emit (compile ids B q) T) (fun v =>
        buildPlan ids B k (keep xs q v) (T+7))

def Safe (ids : Word) (B T : Nat) : PlanTree → Prop
  | .stop _ => True
  | .ask p next => (∃ r, Valid ids B r ∧ p=emit r T) ∧ ∀ v, Safe ids B (T+7) (next v)

def reply (ids : Word) (B i : Nat) (p : Packet) :=
  (WalkLayers.verify (graph ids B i) p).getD false

variable {t : PlanTree} {q : Ask}

theorem sub (l : Listed (visible ids) B xs) (v : Option Bool) :
    Listed (visible ids) B (keep xs q v) := by
  cases v with
  | none => exact l
  | some v => exact routeDown l (test q) v

theorem safePlan (h : Below (visible ids) B) (m : Many (visible ids))
    (l : Listed (visible ids) B xs) : Safe ids B T (buildPlan ids B k xs T) := by
  induction k generalizing xs T with
  | zero => trivial
  | succ k ih =>
    rw [buildPlan]
    split
    · trivial
    cases g : pick ids xs with
    | none => trivial
    | some q =>
      exact ⟨⟨_,valid h m l (reduced g).1,rfl⟩,fun v => ih (sub l v)⟩

theorem early (s : xs.length≤1) (r : i∈xs) : xs.headD 0=i := by
  cases xs with
  | nil => contradiction
  | cons x xs =>
    rw [List.length_cons] at s
    have : xs=[] := List.eq_nil_of_length_eq_zero (by omega)
    subst xs
    exact (List.mem_singleton.mp r).symm

#print axioms safePlan
end ForkPlan
end Envelope
