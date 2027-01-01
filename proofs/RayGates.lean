import RayUnpack
import CountFlags
namespace Envelope
namespace LiteralTest
namespace Rays
open Menus Winners Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {i j n m c D : Nat} {ts : List Item}

variable {xs ys : List Token} {t : Token}

namespace Decide
open Counts Counts.Alphabet
variable {ids targets : Word} {d : Nat}

instance : Inhabited Token := ⟨.old 0⟩

def symbols (ids : Word) (D : Nat) :=
  ids.map Token.old ++ ids.map Token.tick ++
    ids.flatMap fun i => ids.flatMap fun j => (List.range (D+1)).map (Token.pair i j)

def old : Token → Bool
  | .old _ => true
  | _ => false

def atCap (D i : Nat) : Token → Bool
  | .pair x _ b => decide (i=x ∧ D≤b)
  | _ => false

def gates (ids : Word) (D : Nat) : Formula Token :=
  [[count real 2]] ++ [[count old 1]] ++
    ids.map fun i => [forbid (· == Token.tick i),count (atCap D i) 1]

theorem allowed (h : ∀ i, i∈ids ↔ I i) :
    t∈symbols ids D ↔ allows I D t := by
  cases t <;> simp [symbols,allows,h,Nat.lt_succ_iff]
  rename_i i j d
  exact ⟨by rintro ⟨_,a,_,b,_,l,rfl,rfl,rfl⟩;exact ⟨a,b,l⟩,
    fun p => ⟨_,p.1,_,p.2.1,_,p.2.2,rfl,rfl,rfl⟩⟩

theorem rawGate : met xs (count old 1) ↔ hasOld xs := by
  rw [requireLaw]
  constructor
  · rintro ⟨a,m,f⟩
    cases a with
    | old i => exact ⟨_,m⟩
    | _ => contradiction
  rintro ⟨i,m⟩
  exact ⟨_,m,rfl⟩

theorem capGate : met xs (count (atCap D i) 1) ↔ ready D i xs := by
  rw [requireLaw]
  constructor
  · rintro ⟨a,m,f⟩
    cases a with
    | pair x j n =>
      obtain ⟨rfl,l⟩ := of_decide_eq_true f
      exact ⟨_,_,l,m⟩
    | _ => contradiction
  rintro ⟨j,n,l,m⟩
  exact ⟨_,m,by simp [atCap,l]⟩

theorem gatesLaw (h : ∀ i, i∈ids ↔ I i) :
    xs⊆symbols ids D ∧ accepts xs (gates ids D) ↔ admissible I D xs := by
  have a : xs⊆symbols ids D ↔ ∀ t∈xs, allows I D t := by
    simp only [List.subset_def,allowed h]
  rw [a,gates,both,both,Alphabet.one,Alphabet.one,rawGate,countLaw,each]
  simp only [eitherRule,forbidLaw,capGate,beq_iff_eq,exists_eq_right,h]
  constructor
  · rintro ⟨p,⟨l,m⟩,k⟩
    exact ⟨p,fun i b => (k i (p _ b)).resolve_left (fun f => f b),m,l⟩
  rintro ⟨p,k,m,l⟩
  exact ⟨p,⟨l,m⟩,fun i _ => (Classical.em (Token.tick i∈xs)).symm.imp_right (k i)⟩

#print axioms gatesLaw
end Decide
end Rays
end LiteralTest
end Envelope
