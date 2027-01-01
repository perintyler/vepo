import SingletonTraceForce
namespace Cache
namespace SingletonTrace
open Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

theorem cleanLaw : Clean (Edges (plus L P) g f) ↔ Clean (Edges L g f) := by
  constructor
  · exact fun a _ _ _ h => a _ _ _ (edge.mpr (.inl h))
  intro a s d t m
  rcases edge.mp m with h|⟨r,_,_,e,_⟩
  · exact a _ _ _ h
  have p := nonHit f r
  rw [e] at p
  cases p

theorem law :
    (∃ u, Follows (plus L P) g f c u) ↔ (∃ u, Follows L g f c u) ∧ Guard L P g f := by
  rw [Obligation.criterion,Obligation.criterion,Test,Test,cleanLaw,coldLaw]
  constructor
  · rintro ⟨a,⟨b,d⟩,z⟩
    refine ⟨⟨a,b,?_⟩,d⟩
    intro s
    obtain ⟨l,m,y⟩ := z s
    exact ⟨l,m,fun _ h => y _ (keeps h)⟩
  rintro ⟨⟨a,b,z⟩,d⟩
  refine ⟨a,⟨b,d⟩,?_⟩
  intro s
  obtain ⟨l,m,y⟩ := z s
  exact ⟨l,m,fun _ h => y _ ((fixed d).mp h)⟩

def Possible (L : List (Event X E) → Prop) (g : Label X E O) (f : X → K) :=
  ∃ c u, Follows L g f c u

theorem sameBudgets :
    (∀ c, (∃ u, Follows (plus L P) g f c u) ↔ ∃ u, Follows L g f c u) ↔
      (Possible L g f → Guard L P g f) := by
  constructor
  · rintro a ⟨c,u,h⟩
    exact (law.mp ((a c).mpr ⟨u,h⟩)).2
  intro a c
  rw [law]
  exact ⟨And.left,fun p => ⟨p,a ⟨c,p⟩⟩⟩

theorem preserves : Preserves (plus L P) f g h ↔
    (Guard L P g f → Preserves L f g h ∧ (Possible L g f → Guard L P h f)) := by
  constructor
  · intro a m
    refine ⟨fun d p => (law.mp (a d (law.mpr ⟨p,m⟩))).1,?_⟩
    rintro ⟨c,u,p⟩
    exact (law.mp (a c (law.mpr ⟨⟨u,p⟩,m⟩))).2
  intro a c p
  obtain ⟨b,m⟩ := law.mp p
  exact law.mpr ⟨(a m).1 c b,(a m).2 ⟨_,b⟩⟩

#print axioms cleanLaw
#print axioms law
#print axioms sameBudgets
#print axioms preserves
end SingletonTrace
end Cache
