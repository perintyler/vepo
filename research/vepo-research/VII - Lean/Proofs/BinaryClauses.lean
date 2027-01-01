import BinaryRuns
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace Alternating
variable {h m k : Nat}

abbrev Lit := Nat × Bool
abbrev Clause := List Lit
abbrev Formula := List Clause

def sat (x : Bits) (l : Lit) := if x l.1=l.2 then 1 else 0
def count (x : Bits) (ls : Clause) := (ls.map (sat x)).sum
def emit (l : Lit) : Site :=
  ⟨l.1,if l.2 then [] else [a],if l.2 then [a] else []⟩
def sep : Site := ⟨0,[b],[b]⟩

def board (tail : Clause) : Formula → List Site
  | [] => tail.map emit
  | c::cs => c.map emit ++ sep::board tail cs

def runs (x : Bits) (cs : Formula) := cs.map (count x)
def loss (x : Bits) (cs : Formula) :=
  (cs.map (fun c => if count x c=0 then 1 else 0)).sum

theorem emitLaw (l : Lit) (x : Bits) :
    (emit l).word (x l.1)=runA (sat x l) := by
  unfold Site.word emit runA sat
  cases l.2 <;> cases x l.1 <;> rfl

theorem togetherA (k z : Nat) : runA k ++ runA z=runA (k+z) := by
  induction k with
  | zero => simp [runA]
  | succ k ih =>
    rw [Nat.succ_add]
    simp only [runA,List.replicate_succ,List.cons_append] at ih ⊢
    rw [ih]

theorem literals (x : Bits) (ls : Clause) : render (ls.map emit) x=runA (count x ls) := by
  induction ls with
  | nil => rfl
  | cons l ls ih =>
    rw [List.map_cons,renderStep,ih]
    change (emit l).word (x l.1)++_=_
    rw [emitLaw,togetherA]
    simp [count]

theorem layout (x : Bits) (cs : Formula) (tail : Clause) :
    render (board tail cs) x=source (count x tail) (runs x cs) := by
  induction cs with
  | nil => exact literals x tail
  | cons c cs ih =>
    have e (u v : List Site) : render (u++v) x=render u x++render v x :=
      List.flatMap_append
    have s : sep.word (x sep.i)=[b] := by cases x sep.i <;> rfl
    rw [board,e,literals,renderStep,s,ih]
    rfl

#print axioms layout
end Alternating
end Residual
end Alignment
end CutModel
