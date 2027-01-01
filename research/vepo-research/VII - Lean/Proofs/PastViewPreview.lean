import PastViewLaw
namespace Cache
namespace PastView
open SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

theorem fromHistory (g : Label X E O)
    (u : ∀ q t x y, g q t=g x y → q.map (encode f)=x.map (encode f)) :
    Remembers g f := by
  have v (q : List (Event X E)) (k : K) :
      Supplied q f k ↔ ∃ e∈q.map (encode f), e.1=.ok k := by
    constructor
    · rintro ⟨e,m,b⟩
      exact ⟨_,List.mem_map_of_mem m,b⟩
    rintro ⟨e,m,b⟩
    obtain ⟨z,h,rfl⟩ := List.mem_map.mp m
    exact ⟨z,h,b⟩
  intro q t x y e k
  rw [v,v,u _ _ _ _ e]

theorem remembersPast (f : X → K) (d : Nat) : Remembers (observe (E:=E) f d) f :=
  fromHistory _ (fun _ _ _ _ h => congrArg Prod.fst h)

theorem preview (d : Nat) :
    (∃ u, Follows (plus L P) (observe f d) f c u) ↔ ∃ u, Follows L (observe f d) f c u :=
  law (safe (remembersPast f d))

theorem compare (a b : Nat) :
    BudgetOrder.Preserves (plus L P) f (observe f a) (observe f b) ↔
    BudgetOrder.Preserves L f (observe f a) (observe f b) :=
  comparison (safe (remembersPast _ _)) (safe (remembersPast _ _))

def footprint (f : X → K) (q : List (Event X E)) (_ : List (Event X E)) :=
  fun k => Supplied q f k

theorem remembersSet (f : X → K) : Remembers (footprint (E:=E) f) f :=
  fun _ _ _ _ e k => Iff.of_eq (congrFun e k)

theorem strict :
    let ts : List (List (Event Nat Unit)) := [[(.ok 0,false)]]
    let p := fun r : Except Unit Nat => r=.ok 1
    Guard (corpus ts) p SingletonTrace.right id ∧
    ¬Safe (corpus ts) p SingletonTrace.right id := by
  intro ts p
  constructor
  · have m : allows ts [.ok 1] SingletonTrace.right id=true := by decide +kernel
    exact fun r h => allowsLaw.mp m r (List.mem_singleton.mpr h)
  intro a
  have u := (a (.ok 1) rfl).2 0
  have q : Common (corpus ts) SingletonTrace.right id (after SingletonTrace.right (.ok 1)) 0 := by
    refine ⟨⟨[(.ok 0,false)],[],by simp [corpus,ts],rfl⟩,?_⟩
    intro q t m z
    simp [corpus,ts] at m
    cases q with
    | nil => cases z
    | cons x q =>
      simp at m
      obtain ⟨rfl,_,_⟩ := m
      exact ⟨(.ok 0,false),by simp,rfl⟩
  cases u q

#print axioms fromHistory
#print axioms remembersPast
#print axioms preview
#print axioms compare
#print axioms remembersSet
#print axioms strict
end PastView
end Cache
