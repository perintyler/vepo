import LossAdaptive
namespace Envelope
namespace ForkLoss
open RankedFork AuditWalk ForkClass ForkHorizon ForkLimited KeepTrial Transcript
variable {ids w hs : Word} {es gs : Edges} {a b x y z c d i B h k m n e : Nat} {tests : List Word}

abbrev Tape := List (Option Response)

def send (f : Word → Response) : List Word → List Bool → Tape
  | [],_ => []
  | w::ws,mask => (if mask.headD false then none else some (f w))::send f ws mask.tail

def disagreements (f g : Word → Response) (ws : List Word) :=
  ws.map fun w => decide (f w≠g w)

def gaps (f g : Word → Response) (ws : List Word) :=
  ws.countP fun w => decide (f w≠g w)

variable {mask : List Bool} {f g : Word → Response}

theorem eraseAll (f g : Word → Response) (ws : List Word) :
    let mask := disagreements f g ws
    send f ws mask=send g ws mask ∧ mask.count true=gaps f g ws := by
  induction ws with
  | nil => simp [send,disagreements,gaps]
  | cons w ws ih =>
    dsimp only at ih
    by_cases a : f w=g w <;>
      simp [disagreements,send,gaps,a] at ih ⊢ <;> exact ih

def Fixed (ids : Word) (B i h e : Nat) (ws : List Word) (decode : Tape → Bool) :=
  ∀ es, Small ids es i h → ∀ mask : List Bool, mask.count true≤e →
    decode (send (read ids es) ws mask)=accepts ids B i h es

variable {dec : Tape → Bool}

theorem separate (s : Domain ids B i h) (u : Fixed ids B i h e tests dec)
    (a : Small ids es i h) (b : accepts ids B i h es=false) :
    e+1≤gaps (read ids es) (read ids (graph ids B i)) tests := by
  apply Nat.le_of_not_gt
  intro p
  let mask := disagreements (read ids es) (read ids (graph ids B i)) tests
  obtain ⟨l,q⟩ := eraseAll (read ids es) (read ids (graph ids B i)) tests
  have c : mask.count true≤e := Nat.le_trans (Nat.le_of_eq q) (by omega)
  have y := u es a mask c
  rw [show send _ _ mask=_ from l,u _ (control s) _ c,yes,b] at y
  contradiction

#print axioms eraseAll
#print axioms separate
end ForkLoss
end Envelope
