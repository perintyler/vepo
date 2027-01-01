import RecodeAll
namespace Cache
namespace SingletonTrace
open Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

def plus (L : List (Event X E) → Prop) (P : Except E X → Prop) (q : List (Event X E)) :=
  L q ∨ ∃ r, P r ∧ q=[(r,false)]

def before (g : Label X E O) (r : Except E X) := g [] [(r,false)]
def after (g : Label X E O) (r : Except E X) := g [(r,false)] []

def Guard (L : List (Event X E) → Prop) (P : Except E X → Prop)
    (g : Label X E O) (f : X → K) :=
  ∀ r, P r →
    (∀ k, ¬Forced (Edges L g f) (before g r) k) ∧
    (∀ k, Forced (Edges L g f) (after g r) k → (encode f (r,false)).1=.ok k)

theorem edge :
    Edges (plus L P) g f s e t ↔ Edges L g f s e t ∨
      ∃ r, P r ∧ before g r=s ∧ encode f (r,false)=e ∧ after g r=t := by
  constructor
  · rintro ⟨q,x,y,(m|⟨r,u,v⟩),rfl,rfl,rfl⟩
    · exact .inl ⟨q,x,y,m,rfl,rfl,rfl⟩
    right
    have z := congrArg List.length v
    simp at z
    have q0 : q=[] := List.eq_nil_of_length_eq_zero (by omega)
    subst q
    simp at v
    obtain ⟨rfl,rfl⟩ := v
    exact ⟨_,u,rfl,rfl,rfl⟩
  rintro (⟨q,x,y,m,rfl,rfl,rfl⟩|⟨r,m,rfl,rfl,rfl⟩)
  · exact ⟨q,x,y,.inl m,rfl,rfl,rfl⟩
  exact ⟨[],(r,false),[],.inr ⟨r,m,rfl⟩,rfl,rfl,rfl⟩

theorem init :
    Init (plus L P) g s ↔ Init L g s ∨ ∃ r, P r ∧ before g r=s := by
  constructor
  · rintro ⟨q,(m|⟨r,u,rfl⟩),rfl⟩
    · exact .inl ⟨q,m,rfl⟩
    exact .inr ⟨_,u,rfl⟩
  rintro (⟨q,m,rfl⟩|⟨r,m,rfl⟩)
  · exact ⟨q,.inl m,rfl⟩
  exact ⟨_,.inr ⟨_,m,rfl⟩,rfl⟩

theorem nonHit (f : X → K) (r : Except E X) : (encode f (r,false)).2=false := by
  cases r <;> rfl

#print axioms edge
#print axioms init
#print axioms nonHit
end SingletonTrace
end Cache
