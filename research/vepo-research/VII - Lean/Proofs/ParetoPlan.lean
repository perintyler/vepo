import ParetoReport
namespace Envelope
namespace ForkPareto
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight ForkReturn
variable {r : Nat}

def plan (ids : Word) (T i k d : Nat) :=
  if d≤2*ids.length then ForkReturn.plan ids T i k
  else emit ids (marks ids T i k) T i (more ids i k)

def quote (ids : Word) (i k d : Nat) :=
  if d≤2*ids.length then minimumLength ids i k else cheap ids i k

def feasible (ids : Word) (i k d n : Nat) :=
  decide (2*ids.length≤d ∧ quote ids i k d≤n)

theorem feasibleLaw : feasible ids i k d n=true ↔ possible ids i k d n := by
  unfold feasible
  rw [decide_eq_true_eq]
  unfold possible quote
  split <;> split <;> omega

theorem size (b : Below (visible ids) T) (u : ids.Nodup) :
    let p := plan ids T i k d
    p.inputs.length=quote ids i k d ∧
    (p.inputs.eraseDups.length≤d ↔ 2*ids.length≤d) := by
  simp only [plan,quote]
  split
  · obtain ⟨a,h⟩ := ForkReturn.size (T:=T) (i:=i) (k:=k) u
    exact ⟨h,by rw [a]⟩
  obtain ⟨a,h⟩ := counts (i:=i) (k:=k) b u
  exact ⟨h,by change (inputs ids T (more ids i k)).eraseDups.length≤d ↔ _;omega⟩

theorem check (s : Domain ids B i k) (l : B≤T) (g : Bound (visible ids) (expose ids es) T)
    (p : detects ids es i k) : ForkLadder.accept (ForkSlots.trim es T) (plan ids T i k d)=true ↔
    InClass ids B i es := by
  unfold plan
  split
  · exact ForkReturn.check s l g p
  have c : Bound (visible ids) (expose ids (ForkSlots.trim es T)) T := by rwa [ForkSlots.trimLaw g]
  rw [observe c ForkSlots.isolated s tagged,ForkSlots.trimLaw g,sufficesAt s l g p]

#print axioms size
#print axioms feasibleLaw
#print axioms check
end ForkPareto
end Envelope
