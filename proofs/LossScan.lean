import LossOpponent
namespace Envelope
namespace ForkLoss
open RankedFork AuditWalk ForkClass ForkHorizon ForkLimited KeepTrial Transcript
variable {ids w hs : Word} {es gs : Edges} {a b x y z c d i B h k m n e : Nat} {tests : List Word}

abbrev Strategy := Tree Word Response Bool
abbrev RetryTree := Tree Word (Option Response) Bool

def scan (f : Word → Response) : List Word → Strategy
  | [] => .stop true
  | w::ws => .ask w fun v => if v=f w then scan f ws else .stop false

variable {f g : Word → Response} {tree : Strategy}

theorem scanLaw (f g : Word → Response) (ws : List Word) :
    readout f (scan g ws)=ws.all (fun w => decide (f w=g w)) ∧
    (Transcript.trace f (scan g ws)).length≤ws.length := by
  induction ws with
  | nil => exact ⟨rfl,Nat.le_refl _⟩
  | cons w ws ih =>
    by_cases b : f w=g w
    · simpa [scan,readout,Transcript.trace,b] using ih
    simp [scan,readout,Transcript.trace,b]

def validator (ids : Word) (B i h : Nat) :=
  scan (read ids (graph ids B i)) (queries ids i h)

theorem run (s : Domain ids B i h) (es : Edges) :
    readout (read ids es) (validator ids B i h)=accepts ids B i h es ∧
    (Transcript.trace (read ids es) (validator ids B i h)).length≤size ids i h :=
  ⟨(scanLaw _ _ _).1,by rw [←length s];exact (scanLaw _ _ _).2⟩

theorem modelPath (s : Domain ids B i h)
    (u : ∀ es, Small ids es i h → readout (read ids es) tree=accepts ids B i h es) :
    size ids i h≤(Transcript.trace (read ids (graph ids B i)) tree).length := by
  apply chargeBound s
  intro es a b
  apply Classical.byContradiction
  intro e
  have z := Transcript.stable (read ids (graph ids B i)) (read ids es) tree fun w m =>
    Eq.symm (Classical.byContradiction fun j => e ⟨w,m,j⟩)
  rw [u _ (control s),yes,u _ a,b] at z
  contradiction

#print axioms run
#print axioms modelPath
end ForkLoss
end Envelope
