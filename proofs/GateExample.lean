import GateAlias
namespace Envelope
namespace ForkGate
open RankedFork AuditWalk Leaves ForkClass
variable {ids w u v : Word} {es : Edges} {I : Nat → Prop} {H : Row} {x y z a b c d i j k m n δ T : Nat}

open EmitGraph KeepTrial
variable {h B U : Nat} {r : Bool} {ws : List Word}

def straight : Edges := [(1,0),(2,0)]

theorem separation :
    (∀ w, Over (visible [1,2]) w → ∀ c,
       Picks (expose [1,2] detour) w c ↔ Picks (expose [1,2] straight) w c) ∧
    ¬InClass [1,2] 4 0 detour ∧
    ∀ r, observe straight (make r 5 0 [1,2])=true ∧ observe detour (make r 5 0 [1,2])=false := by
  have a : World (visible [1,2]) 4 0 := ⟨by decide,by simp [visible]⟩
  have eq : expose [1,2] straight=row (visible [1,2]) 4 0 := model a
  refine ⟨fun w o c => by rw [eq];exact alias o,different,?_⟩
  intro r
  have b : Below (visible [1,2]) 4 := by simp [Below,visible]
  have o : Over (visible [1,2]) [1,2] := fun _ h => h
  have l := Nat.lt_succ_self 4
  have g : Bound (visible [1,2]) (expose [1,2] straight) 5 :=
    by rw [eq];exact Attached.raiseBound (RankedFork.bounded b) (Nat.le_of_lt l)
  have z : Isolated straight 5 := by simp [Isolated,straight];intros;omega
  have t : Bound (visible [1,2]) (expose [1,2] detour) 5 := by
    refine ⟨fun x m => Nat.lt_trans (b x m) l,?_⟩
    rintro x y n ⟨v,p⟩
    have f := routes v p
    refine ⟨v,?_⟩
    have := b x v
    omega
  have d : Isolated detour 5 := by simp [Isolated,detour];intros;omega
  rw [(signal g z o (by decide) (by decide)).2,(signal t d o (by decide) (by decide)).2]
  decide +kernel

#print axioms separation
#print axioms membership
end ForkGate
end Envelope
