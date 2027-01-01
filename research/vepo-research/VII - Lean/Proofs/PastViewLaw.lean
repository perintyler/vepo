import PastViewPrefix
namespace Cache
namespace PastView
open SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

def Safe (L : List (Event X E) → Prop) (P : Except E X → Prop)
    (g : Label X E O) (f : X → K) :=
  ∀ r, P r →
    (∀ k, ¬Common L g f (before g r) k) ∧
    (∀ k, Common L g f (after g r) k → (encode f (r,false)).1=.ok k)

def Remembers (g : Label X E O) (f : X → K) :=
  ∀ q t u v, g q t=g u v → ∀ k, Supplied q f k ↔ Supplied u f k

theorem safe (u : Remembers g f) : Safe L P g f := by
  have h (q t) (k) (a : Common L g f (g q t) k) : Supplied q f k := by
    obtain ⟨⟨x,y,m,z⟩,p⟩ := a
    exact (u x y q t z k).mp (p x y m z)
  intro r _
  constructor
  · intro k a
    obtain ⟨_,e,_⟩ := h [] [(r,false)] k a
    cases e
  intro k a
  obtain ⟨_,e,b⟩ := h [(r,false)] [] k a
  rw [List.mem_singleton] at e
  rwa [e] at b

theorem guardLaw (p : Safe L P g f) (a : Cold (Edges L g f) (Init L g)) :
    Guard L P g f := by
  intro r v
  exact ⟨fun k q => (p r v).1 k (common a q),fun k q => (p r v).2 k (common a q)⟩

theorem law (p : Safe L P g f) :
    (∃ u, Follows (plus L P) g f c u) ↔ ∃ u, Follows L g f c u := by
  apply SingletonTrace.sameBudgets.mpr _ c
  rintro ⟨d,h⟩
  exact guardLaw p (Obligation.criterion.mp h).2.1

theorem comparison (a : Safe L P g f) (b : Safe L P h f) :
    Preserves (plus L P) f g h ↔ Preserves L f g h := by
  simp only [BudgetOrder.Preserves,law a,law b]

#print axioms safe
#print axioms guardLaw
#print axioms law
#print axioms comparison
end PastView
end Cache
