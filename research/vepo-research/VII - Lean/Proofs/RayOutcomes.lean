import RayRules
namespace Envelope
namespace LiteralTest
namespace Rays
open Menus Winners Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {i j n m c D : Nat} {ts : List Item}

variable {xs ys : List Token} {t : Token}

namespace Decide
open Counts Counts.Alphabet
variable {ids targets : Word} {d : Nat}

def wins (T : Table) (targets : Word) (c : Nat) : Formula Token :=
  [[present T c]] ++ targets.map (fun d => [absent T d,beats T c d])

theorem winsLaw (z : hasOld xs) (h : covers T targets) :
    accepts xs (wins T targets c) ↔ first (bill (price T) xs) c := by
  rw [wins,both,Alphabet.one,feasible,each]
  simp only [eitherRule,missing]
  constructor
  · rintro ⟨⟨n,t⟩,a⟩
    refine ⟨n,t,?_⟩
    intro d m r
    exact (prefers t r).mp ((a d (listed z h r)).resolve_left (by simp [r]))
  rintro ⟨n,t,a⟩
  refine ⟨⟨n,t⟩,?_⟩
  intro d _
  cases e : bill (price T) xs d with
  | none => exact .inl rfl
  | some j => exact .inr ((prefers t e).mpr (a _ _ e))

def loses (T : Table) (c : Nat) : Option Nat → Formula Token
  | none => [[absent T c]]
  | some d => [[present T c]] ++ [[present T d]] ++ [[beats T d c]]

def challenges (targets : Word) (c : Nat) :=
  none::(targets.filter (· != c)).map some

theorem losesLaw (z : hasOld xs) (h : covers T targets) :
    (∃ d∈challenges targets c, accepts xs (loses T c d)) ↔
      ¬first (bill (price T) xs) c := by
  simp only [challenges,List.mem_cons,List.mem_map,List.mem_filter,bne_iff_ne]
  constructor
  · rintro ⟨d,r,a⟩ ⟨n,t,u⟩
    rcases r with rfl|⟨i,⟨_,b⟩,rfl⟩
    · rw [loses,Alphabet.one,missing,t] at a
      contradiction
    rw [loses,both,both,Alphabet.one,Alphabet.one,Alphabet.one,feasible,feasible] at a
    obtain ⟨⟨_,⟨j,q⟩⟩,v⟩ := a
    have e := (prefers q t).mp v
    have f := u _ _ q
    unfold Before at *
    omega
  intro r
  cases e : bill (price T) xs c with
  | none => exact ⟨none,Or.inl rfl,by rw [loses,Alphabet.one,missing];exact e⟩
  | some n =>
    apply Classical.byContradiction
    intro b
    apply r
    refine ⟨n,e,?_⟩
    intro i j q
    by_cases a : i=c
    · subst i
      rw [e] at q
      exact Or.inr ⟨Option.some.inj q,Nat.le_refl _⟩
    by_cases v : Before n c j i
    · exact v
    apply False.elim
    apply b
    refine ⟨some i,Or.inr ⟨_,⟨listed z h q,a⟩,rfl⟩,?_⟩
    rw [loses,both,both,Alphabet.one,Alphabet.one,Alphabet.one,feasible,feasible,prefers q e]
    exact ⟨⟨⟨_,e⟩,⟨_,q⟩⟩,by unfold Before at *;omega⟩

#print axioms losesLaw
end Decide
end Rays
end LiteralTest
end Envelope
