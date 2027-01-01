import PlanInspect
namespace Envelope
namespace ForkPlan
open RankedFork OrderedDepth AuditWalk Leaves
variable {ids xs : Word} {a b i j x y c n m B d k e T : Nat}

open Transcript EmitGraph
variable {t : PlanTree} {q : Ask} {p : Packet}

def ready (ids : Word) (B : Nat) (xs : Word) :=
  ids.all (fun a => decide (a<B)) &&
  ids.any (fun a => ids.any (fun b => a != b)) &&
  xs.all (fun i => decide (i≤B) && !ids.contains i) &&
  decide xs.Nodup && !xs.isEmpty

def Domain (ids : Word) (B : Nat) (xs : Word) :=
  Below (visible ids) B ∧ Many (visible ids) ∧ Listed (visible ids) B xs ∧
    xs.Nodup ∧ xs≠[]

theorem readyLaw : ready ids B xs=true ↔ Domain ids B xs := by
  simp only [ready,Bool.and_eq_true,List.all_eq_true,List.any_eq_true,
    decide_eq_true_eq,bne_iff_ne,Bool.not_eq_true']
  simp [Domain,Below,Many,Listed,World,visible]
  grind

def launch (ids : Word) (B : Nat) (xs : Word) (e T : Nat) : Option (Nat × PlanTree) :=
  if ready ids B xs then some (trials ids xs e,program ids B xs e T) else none

theorem rejects : launch ids B xs e T=none ↔ ¬Domain ids B xs := by
  simp [launch,←readyLaw]

theorem contract (g : launch ids B xs e T=some (k,t)) :
    Domain ids B xs ∧ Safe ids B (max B T) t ∧
    (∀ i∈xs, Retry.Robust (reply ids B i) i t e k) ∧
    ∀ y, (∃ z, Safe ids B (max B T) z ∧
      ∀ i∈xs, Retry.Robust (reply ids B i) i z e y) ↔ k≤y := by
  unfold launch at g
  split at g
  · rename_i w
    cases g
    have h := readyLaw.mp w
    obtain ⟨a,b,c,d,_⟩ := h
    have s := runLaw a b c d e T
    exact ⟨readyLaw.mp w,s.1,s.2,minimum a b c d e T⟩
  contradiction

#print axioms rejects
#print axioms contract
end ForkPlan
end Envelope
