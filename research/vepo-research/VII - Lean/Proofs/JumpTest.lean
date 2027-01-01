import JumpRule
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
namespace Fixed
variable {k : Nat}
variable {z : Nat}

namespace Jump
variable {r : Request} {p : Nat → Bool}

def valid (r : Request) :=
  Width.valid r.sources r.bound r.old && Width.valid r.sources r.bound r.new &&
  r.patch.all (fun c => can r.sources r.bound r.new c.1 c.2)

theorem validLaw : valid r=true ↔ Valid r := by
  simp only [valid,Bool.and_eq_true,Width.validLaw,List.all_eq_true,canLaw,Valid,Sub,H]
  simp [Prod.forall,and_assoc]

def common (r : Request) (x y : Nat) :=
  can r.sources r.bound r.old x y && can r.sources r.bound r.new x y &&
    decide ((x,y)∉r.patch)

theorem commonLaw : common r x y=true ↔ Common r x y := by
  simp [common,Common,H,canLaw,and_assoc]

def provide (ids : Word) (B : Nat) (T : Winners.Table) (f : Nat → Nat → Bool)
    (j : Nat) (p : Nat → Bool) :=
  ids.all fun i => match T i j with
    | some (d+1) => (List.range B).any fun x => p x && decide (T i x=some d) && f x j
    | _ => true

theorem provideLaw {f : Nat → Nat → Bool} (e : ∀ x y, f x y=true ↔ E x y)
    (l : ∀ x, E x j → x<B) :
    provide ids B T f j p=true ↔ Provide ids T E j (fun x => p x=true) := by
  rw [provide,List.all_eq_true,Provide]
  apply forall_congr'
  intro i
  apply forall_congr'
  intro _
  cases z : T i j with
  | none => simp
  | some n =>
    cases n with
    | zero => simp
    | succ n =>
      simp only [List.any_eq_true,List.mem_range,Bool.and_eq_true,decide_eq_true_eq,e]
      simp only [Option.some.injEq,Nat.succ.injEq,forall_eq']
      exact ⟨fun ⟨x,_,⟨s,t⟩,u⟩ => ⟨x,s,t,u⟩,fun ⟨x,s,t,u⟩ => ⟨x,l x u,⟨s,t⟩,u⟩⟩

def need (r : Request) (j : Nat) (p : Nat → Bool) :=
  r.patch.all (fun c => decide (c.2≠j) || p c.1) &&
    (provide r.sources r.bound r.old (common r) j p &&
     provide r.sources r.bound r.new
       (fun x y => common r x y || decide ((x,y)∈r.patch)) j p)

theorem needLaw (v : Valid r) :
    need r j p=true ↔ Need r j (fun x => p x=true) := by
  have g (x y) : (common r x y || decide ((x,y)∈r.patch))=true ↔
      union (Common r) (H r) x y := by simp [union,H,commonLaw]
  rw [need,Bool.and_eq_true,Bool.and_eq_true,provideLaw (E:=Common r)
    (fun _ _ => commonLaw) (fun _ e => e.1.1),
    provideLaw g (fun _ e => Or.elim e (fun t => t.1.1) (fun t => (v.2.2 _ _ t).1))]
  simp only [Need,List.all_eq_true,Prod.forall,Bool.or_eq_true,decide_eq_true_eq,H]
  grind

def possible (r : Request) :=
  valid r && (List.range r.bound).all fun j => need r j (fun _ => true)

theorem possibleLaw : possible r=true ↔ ∃ E, Pair r E := by
  simp only [possible,Bool.and_eq_true,validLaw,List.all_eq_true,List.mem_range,unrestricted]
  exact ⟨fun ⟨v,g⟩ => ⟨v,fun j a => by simpa using (needLaw v).mp (g j a)⟩,
    fun ⟨v,g⟩ => ⟨v,fun j a => (needLaw v).mpr (by simpa using g j a)⟩⟩

#print axioms possibleLaw
end Jump
end Fixed
end Geometry
end Rewire
end Envelope
