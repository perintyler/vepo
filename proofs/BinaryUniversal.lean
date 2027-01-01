import BinaryTruth
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace Alternating
variable {h m k : Nat}

def lift (vs : List Nat) (f : Energy) :=
  (guesses vs).foldr (fun x m => max (-f x) m) 0

theorem enough (vs : List Nat) (f : Energy) (x : Bits) :
    0 ≤ f (project vs x)+lift vs f := by
  have a : project vs x∈guesses vs := by
    induction vs with
    | nil => exact List.mem_cons_self
    | cons i is ih =>
      rw [guesses,projectStep]
      have h : x i∈[false,true] := by cases x i <;> simp
      exact List.mem_map.mpr ⟨_,pairIn h ih,rfl⟩
  suffices ∀ ys : List Bits, project vs x∈ys →
      -f (project vs x)≤ys.foldr (fun y m => max (-f y) m) 0 by
    have := this _ a
    unfold lift
    omega
  intro ys
  induction ys with
  | nil => simp
  | cons y ys ih =>
    intro m
    rw [List.foldr_cons]
    rcases List.mem_cons.mp m with e|p
    · rw [e]
      omega
    have := ih p
    omega

def clauses (vs : List Nat) (f : Energy) :=
  encode vs (fun x => (f x+lift vs f).toNat)

theorem correctLoss (vs : List Nat) (f : Energy) (x : Bits) :
    (loss x (clauses vs f) : Int) = f (project vs x)+lift vs f := by
  rw [clauses,encoded,Int.toNat_of_nonneg (enough ..)]

def costShift (vs : List Nat) (f : Energy) :=
  bias (clauses vs f)+2*lift vs f

theorem universal {vs : List Nat} {f : Energy} (h : Supported vs f) (x : Bits) :
    let cs := clauses vs f
    energy (target cs.length) (file cs []) x=costShift vs f+2*f x := by
  dsimp only
  rw [charge,correctLoss,h (project vs x) x (fun k m => by simp [project,m])]
  rw [costShift,show count x []=0 by rfl]
  omega

#print axioms universal
end Alternating
end Residual
end Alignment
end CutModel
