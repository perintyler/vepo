import ParetoPlan
namespace Envelope
namespace ForkPareto
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight ForkReturn
variable {r : Nat}

def offer (ids : Word) (T i k d n : Nat) :=
  if feasible ids i k d n then some (plan ids T i k d) else none

def run (ids : Word) (T i k d n : Nat) (es : Edges) :=
  (offer ids T i k d n).map (ForkLadder.accept (ForkSlots.trim es T))

theorem spec (s : Domain ids B i k) (l : B≤T) (g : Bound (visible ids) (expose ids es) T)
    (p : detects ids es i k) :
    (run ids T i k d n es=none ↔ ¬possible ids i k d n) ∧
    (run ids T i k d n es=some true ↔ possible ids i k d n ∧ InClass ids B i es) ∧
    (run ids T i k d n es=some false ↔ possible ids i k d n ∧ ¬InClass ids B i es) := by
  simp only [run,offer]
  split
  · rename_i t
    have a := feasibleLaw.mp t
    have b := check (d:=d) s l g p
    simp [a,b,←Bool.not_eq_true]
  rename_i t
  have a := mt feasibleLaw.mpr t
  simp [a]

theorem supplied (b : Below (visible ids) T) (u : ids.Nodup) {p : EmitGraph.Packet}
    (r : offer ids T i k d n=some p) :
    p.inputs.eraseDups.length≤d ∧ p.inputs.length≤n := by
  unfold offer at r
  split at r
  · rename_i t
    obtain rfl := Option.some.inj r
    have z := of_decide_eq_true t
    obtain ⟨a,c⟩ := size (d:=d) (i:=i) (k:=k) b u
    exact ⟨c.mpr z.1,a ▸ z.2⟩
  contradiction

#print axioms spec
#print axioms supplied
#print axioms dagPrice
#print axioms cyclicPrice
end ForkPareto
end Envelope
