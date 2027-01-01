import TollPrice
namespace Envelope
namespace ForkLadder
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}


inductive Label where
  | anchor
  | helper (x : Nat)
  | mid (x : Nat)
  | rail (x : Nat)
  | via (x : Nat)
  | tip (x : Nat)

open Label

def code (T : Nat) : Label → Nat
  | anchor => T
  | helper x => T+1+5*x
  | mid x => T+2+5*x
  | rail x => T+3+5*x
  | via x => T+4+5*x
  | tip x => T+5+5*x

def readLabel (T n : Nat) : Label :=
  if n=T then anchor else
  let j := n-(T+1)
  if j%5=0 then helper (j/5) else if j%5=1 then mid (j/5) else
  if j%5=2 then rail (j/5) else if j%5=3 then via (j/5) else tip (j/5)

variable {r t : Label}

@[simp] theorem decode : readLabel T (code T r)=r := by
  cases r <;> simp [code,readLabel] <;> grind

@[simp] theorem inj : code T r=code T t ↔ r=t := by
  exact ⟨fun p => by simpa using congrArg (readLabel T) p,fun p => p ▸ rfl⟩

theorem tall (T : Nat) (r : Label) : T≤code T r := by
  cases r <;> simp [code] <;> omega

def middle (ids : Word) (T : Nat) := ids.map fun x => code T (mid x)
def upper (w : Word) (T : Nat) := w.map fun x => code T (tip x)
def raw (ids w : Word) (T : Nat) := middle ids T ++ upper w T

def labels (ids w : Word) := anchor :: (ids.map helper ++ ids.map mid ++
  (List.range (w.length+1)).map rail ++ w.map via ++ w.map tip)

def parents (ids w : Word) (T : Nat) : Label → Word
  | anchor => []
  | helper x => T :: ids.filter fun a => a≠x
  | mid x => [x,code T (helper x)]
  | rail 0 => middle ids T
  | rail (x+1) => [code T (rail x)]
  | via _ => [T,code T (rail w.length)]
  | tip x => code T (via x) :: ids.filter fun a => a≠x

def make (ids w : Word) (T : Nat) : Extension where
  fresh x := x∈(labels ids w).map (code T)
  parents x := parents ids w T (readLabel T x)

@[simp] theorem rowLaw :
    (make ids w T).parents (code T r)=parents ids w T r := by simp [make]

@[simp] theorem existsLabel : (make ids w T).fresh (code T r) ↔ r∈labels ids w := by
  simp [make]

theorem late : Late T (make ids w T) := by
  intro a p
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp p
  exact tall _ _

#print axioms decode
#print axioms late
end ForkLadder
end Envelope
