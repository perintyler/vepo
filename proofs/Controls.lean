import Cache
import Tags
namespace Controls
open Cache Shared

def cap (n : Nat) : Cap Unit := ⟨1,1,fun _ => n⟩
def once (hit : Bool) : Event Unit Unit := (.ok (),hit)

theorem costMatters : Plan (cap 1) [] [once false,once true] ∧
    ¬ Plan (cap 2) [] [once false,once true] := by
  constructor
  · refine .step (post:=[()]) trivial ?_ ?_ (.step (post:=[]) ?_ ?_ ?_ .stop)
    · simp [Allowed,once]
    · simp [Fits,cap]
    · simp [Hit,once]
    · simp [Allowed]
    · simp [Fits,cap]
  · intro run
    cases run with
    | @step _ post _ _ _ _ fit tail =>
      cases tail with
      | step hit _ _ _ =>
        cases post with
        | nil => simp [Hit,once] at hit
        | cons x xs =>
          simp only [Fits,cap,List.map_cons,List.sum_cons] at fit
          omega

theorem failedHit :
    ¬ Plan (cap 1) [] [once false, (.error (),true)] := by
  intro run
  cases run with
  | step _ _ _ tail =>
    cases tail with
    | step h _ _ _ => exact h

/-- The coupled diagonal of the two-component response. -/
def verdict (x u y v : Bool) := Vepo.answer x y && !(u && v)

theorem diagonal (x u x' u' : Bool) :
    (∀ b, verdict x u b b = verdict x' u' b b) ↔
    (x && !u) = (x' && !u') := by
  cases x <;> cases u <;> cases x' <;> cases u' <;> decide

theorem separation :
    (∀ b, verdict false false b b = verdict true true b b) ∧
     verdict false false true false ≠ verdict true true true false ∧
     (Vepo.answer false true, !false) ≠ (Vepo.answer true true, !true) := by
  decide

theorem visibleFailure {D : Type} (d : D) (p : Prop) :
    emit (.failed d) p ≠ emit .ready p := by
  simp [emit]

#print axioms costMatters
#print axioms failedHit
#print axioms diagonal
#print axioms separation
#print axioms visibleFailure
end Controls
