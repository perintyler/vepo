import LossCharge
namespace Envelope
namespace ForkLoss
open RankedFork AuditWalk ForkClass ForkHorizon ForkLimited KeepTrial Transcript
variable {ids w hs : Word} {es gs : Edges} {a b x y z c d i B h k m n e : Nat} {tests : List Word}

variable {mask : List Bool} {f g : Word → Response}

def agrees (g : Word → Response) : List Word → Tape → Bool
  | [],[] => true
  | w::ws,v::vs => (v.isNone || v==some (g w)) && agrees g ws vs
  | _,_ => false

theorem matchesAll (g : Word → Response) (ws : List Word) (mask : List Bool) :
    agrees g ws (send g ws mask)=true := by
  induction ws generalizing mask with
  | nil => rfl
  | cons w ws ih =>
    rw [send,agrees]
    split <;> simp [ih]

theorem onlyErased (a : agrees g tests (send f tests mask)=true) :
    gaps f g tests≤mask.count true := by
  induction tests generalizing mask with
  | nil => simp [gaps]
  | cons w ws ih =>
    rw [send,agrees,Bool.and_eq_true] at a
    obtain ⟨u,v⟩ := a
    have z := ih v
    cases mask with
    | nil =>
      simp [gaps] at *
      simp [u]
      exact z
    | cons b bs =>
      cases b with
      | false =>
        simp at u
        simpa [gaps,u] using z
      | true =>
        simp [gaps] at *
        rw [List.countP_cons]
        split <;> omega

def repeatWords (e : Nat) (ws : List Word) := ws.flatMap (List.replicate (e+1))

theorem columns : (repeatWords e tests).length=tests.length*(e+1) := by
  induction tests with
  | nil => simp [repeatWords]
  | cons w ws ih =>
    simp only [repeatWords,List.flatMap_cons,List.length_append,List.length_replicate,
      List.length_cons,Nat.succ_mul] at *
    omega

theorem amplify (u : w∈tests) (a : f w≠g w) :
    e+1≤gaps f g (repeatWords e tests) := by
  induction tests with
  | nil => contradiction
  | cons x xs ih =>
    rw [gaps,repeatWords,List.flatMap_cons,List.countP_append,List.countP_replicate]
    rcases List.mem_cons.mp u with rfl|v
    · simp [a]
    exact Nat.le_trans (ih v) (Nat.le_add_left _ _)

#print axioms onlyErased
#print axioms amplify
end ForkLoss
end Envelope
