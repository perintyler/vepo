import PromiseClass
namespace Envelope
namespace Retry
open Transcript PairOracle
variable {Q R α : Type} {k e m : Nat}

def Robust (f : Q → R) (y : α) : Tree Q (Option R) α → Nat → Nat → Prop
  | .stop x,_,_ => x=y
  | .ask _ _,_,0 => False
  | .ask q next,e,k+1 =>
      Robust f y (next (some (f q))) e k ∧
      (0<e → Robust f y (next none) (e-1) k)

def burn : Nat → Tree Q (Option R) α → Tree Q R α
  | _,.stop x => .stop x
  | 0,.ask q next => .ask q (fun r => burn 0 (next (some r)))
  | e+1,.ask _ next => burn e (next none)

theorem first {t : Tree Q (Option R) α} {y : α} {f : Q → R}
    (h : Robust f y t e k) :
    readout f (burn e t) = y ∧ (trace f (burn e t)).length ≤ k-e := by
  induction t generalizing e k with
  | stop => simp [burn,trace,readout,Robust] at *;exact h
  | ask q next ih =>
    cases k with
    | zero => exact (show False from h).elim
    | succ k =>
      cases e with
      | zero =>
        obtain ⟨v,b⟩ := ih _ h.1
        exact ⟨v,Nat.succ_le_succ b⟩
      | succ e =>
        simpa only [burn,Nat.succ_sub_succ_eq_sub,Nat.sub_zero] using ih _ (h.2 (Nat.succ_pos _))

def repeatAsk (d : α) : Nat → Tree Q R α → Tree Q (Option R) α
  | _,.stop x => .stop x
  | 0,.ask _ _ => .stop d
  | k+1,.ask q next => .ask q (fun
    | some r => repeatAsk d k (next r)
    | none => repeatAsk d k (.ask q next))

theorem retry (d : α) (t : Tree Q R α) (f : Q → R) (k e : Nat)
    (b : (trace f t).length ≤ k-e) :
    Robust f (readout f t) (repeatAsk d k t) e k := by
  induction k generalizing t e with
  | zero =>
    cases t <;> simp [trace] at b
    rfl
  | succ k ih =>
    cases t with
    | stop => rfl
    | ask q next =>
      simp only [trace,List.length_cons] at b
      rw [repeatAsk,Robust]
      refine ⟨ih (next _) e (by omega),fun z => ?_⟩
      exact ih (.ask q next) _ (by rw [trace,List.length_cons];omega)

#print axioms first
#print axioms retry
end Retry
end Envelope
