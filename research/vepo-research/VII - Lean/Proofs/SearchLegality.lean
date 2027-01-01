import SearchWeight
namespace Comparator
namespace Search
open Transcript
variable {Q R S A B : Type} {m n b k e lo : Nat} {ds : List Nat}

open Envelope.Retry

def legal (p : Q → Prop) : Tree Q R A → Prop
  | .stop _ => True
  | .ask q g => p q ∧ ∀ r, legal p (g r)

def restrict (p : Q → Prop) [DecidablePred p] (a : A) : Tree Q R A → Tree Q R A
  | .stop v => .stop v
  | .ask q g => if p q then .ask q (fun r => restrict p a (g r)) else .stop a

theorem restricted (p : Q → Prop) [DecidablePred p] (a : A) (t : Tree Q R A) :
    legal p (restrict p a t) := by
  induction t with
  | stop => trivial
  | ask q g ih =>
    rw [restrict]
    split
    · exact ⟨by assumption,ih⟩
    trivial

theorem keep (p : Q → Prop) [DecidablePred p] (f : Q → R) (a : A)
    (t : Tree Q R A) (h : ∀ q∈trace f t, p q) :
    readout f (restrict p a t)=readout f t ∧ trace f (restrict p a t)=trace f t := by
  induction t with
  | stop => exact ⟨rfl,rfl⟩
  | ask q g ih =>
    have d := ih (f q) (fun _ m => h _ (List.mem_cons_of_mem _ m))
    rw [restrict,ite_eq_left (h q (by simp [trace])),readout,trace,trace,readout,d.1,d.2]
    exact ⟨rfl,rfl⟩

theorem used {p : Q → Prop} {t : Tree Q R A} (f : Q → R) (h : legal p t) :
    ∀ q∈trace f t, p q := by
  induction t with
  | stop => simp [trace]
  | ask q g ih =>
    intro u m
    rcases List.mem_cons.mp m with rfl|v
    · exact h.1
    exact ih _ (h.2 _) _ v

theorem afterBurn {p : Q → Prop} {t : Tree Q (Option R) A}
    (h : legal p t) (e : Nat) : legal p (burn e t) := by
  induction t generalizing e with
  | stop => trivial
  | ask q g ih =>
    cases e with
    | zero => exact ⟨h.1,fun r => ih _ (h.2 (some r)) 0⟩
    | succ e => exact ih _ (h.2 none) e

theorem afterRetry {p : Q → Prop} {t : Tree Q R A}
    (h : legal p t) (a : A) (k : Nat) : legal p (repeatAsk a k t) := by
  induction k generalizing t with
  | zero => cases t <;> trivial
  | succ k ih =>
    cases t with
    | stop => trivial
    | ask q g =>
      refine ⟨h.1,?_⟩
      intro r
      cases r with
      | none => exact ih h
      | some r => exact ih (h.2 r)

#print axioms keep
#print axioms afterRetry
end Search
end Comparator
