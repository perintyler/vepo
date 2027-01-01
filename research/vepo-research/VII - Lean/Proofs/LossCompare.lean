import LossTape
namespace Envelope
namespace ForkLoss
open RankedFork AuditWalk ForkClass ForkHorizon ForkLimited KeepTrial Transcript
variable {ids w hs : Word} {es gs : Edges} {a b x y z c d i B h k m n e : Nat} {tests : List Word}

def batch (ids : Word) (i h e : Nat) := repeatWords e (queries ids i h)

def decode (ids : Word) (B i h e : Nat) :=
  agrees (read ids (graph ids B i)) (batch ids i h e)

theorem fixedWorks (s : Domain ids B i h) :
    Fixed ids B i h e (batch ids i h e) (decode ids B i h e) := by
  intro es a mask l
  have p := fitsOfSmall a
  rw [Bool.eq_iff_iff,correct s p]
  constructor
  · intro z
    apply (certify s p).mpr
    intro w m
    apply Classical.byContradiction
    intro g
    exact (Nat.not_lt_of_ge l) (Nat.le_trans (amplify (e:=e) m g) (onlyErased z))
  intro y
  have f : read ids es=read ids (graph ids B i) := funext fun _ => right s y
  rw [f]
  exact matchesAll _ _ _

theorem fixedPrice (s : Domain ids B i h) :
    (∃ tests dec, Fixed ids B i h e tests dec ∧ tests.length≤n) ↔
      size ids i h*(e+1)≤n := by
  constructor
  · rintro ⟨_,_,f,a⟩
    exact Nat.le_trans (fixedLower s f) a
  intro a
  exact ⟨_,_,fixedWorks (e:=e) s,by rwa [batch,columns,length s]⟩

theorem comparison (s : Domain ids B i h) (e : Nat) :
    (∀ n, (∃ t, Solves ids B i h e n t) ↔ size ids i h+e≤n) ∧
    (∀ n, (∃ tests dec, Fixed ids B i h e tests dec ∧ tests.length≤n) ↔
      size ids i h*(e+1)≤n) :=
  ⟨fun _ => adaptivePrice s,fun _ => fixedPrice s⟩

#print axioms fixedWorks
#print axioms fixedPrice
#print axioms comparison
end ForkLoss
end Envelope
