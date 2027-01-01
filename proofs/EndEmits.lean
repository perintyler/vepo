import EndWeak
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

abbrev Word := List Bool
variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

inductive Emits : List Bool → Nat → Word → Prop
  | nil : Emits [] 0 []
  | short {ms : List Bool} {d : Nat} {w : Word} : Emits ms d w → Emits (false::ms) (d+1) (false::w)
  | long {ms : List Bool} {d : Nat} {w : Word} : Emits ms d w → Emits (false::ms) d (false::false::w)
  | pair {ms : List Bool} {d : Nat} {w : Word} (b : Bool) : Emits ms d w → Emits (true::ms) d (false::b::w)

theorem outputSize (e : Emits ms d w) : w.length+d=2*ms.length := by
  induction e <;> simp_all only [List.length_nil,List.length_cons] <;> omega

theorem join (a : Emits ms i u) (b : Emits ns j v) :
    Emits (ms++ns) (i+j) (u++v) := by
  induction a with
  | nil => simpa using b
  | short _ ih => rw [Nat.succ_add];exact .short ih
  | long _ ih => exact .long ih
  | pair c _ ih => exact .pair c ih

theorem splitLaw : Emits (ms++ns) d w ↔
    ∃ i j u v, i+j=d ∧ u++v=w ∧ Emits ms i u ∧ Emits ns j v := by
  constructor
  · induction ms generalizing d w with
    | nil => exact fun e => ⟨0,_,[],_,Nat.zero_add _,rfl,.nil,e⟩
    | cons c ms ih =>
      intro e
      rw [List.cons_append] at e
      cases e with
      | short a =>
        obtain ⟨i,j,u,v,rfl,rfl,p,q⟩ := ih a
        exact ⟨_,_,_,_,Nat.succ_add _ _,rfl,.short p,q⟩
      | long a =>
        obtain ⟨i,j,u,v,rfl,rfl,p,q⟩ := ih a
        exact ⟨_,_,_,_,rfl,rfl,.long p,q⟩
      | pair b a =>
        obtain ⟨i,j,u,v,rfl,rfl,p,q⟩ := ih a
        exact ⟨_,_,_,_,rfl,rfl,.pair b p,q⟩
  rintro ⟨i,j,u,v,rfl,rfl,p,q⟩
  exact join p q

#print axioms splitLaw
end EndTrim
