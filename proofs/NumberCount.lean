import NumberMinimum
namespace Cache
namespace Numbering
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare Cache.Support Cache.Recode
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {J : Type} {ts : List (List (Event X E))} {eq : X → X → Bool}
  {x y : X} {r : X → J}

theorem image [DecidableEq K] {k : K} :
    k∈used l f ↔ ∃ x∈l, f x=k := members.trans List.mem_map

theorem equalCount [DecidableEq K] [DecidableEq J]
    (h : ∀ x∈l, ∀ y∈l, f x=f y ↔ r x=r y) :
    (used l f).length=(used l r).length := by
  apply Nat.le_antisymm
  · exact size (Holding.unique _) (fun _ => image.mp)
      (fun x p => image.mpr ⟨x,p,rfl⟩) (fun x p y q => (h x p y q).mpr)
  exact size (Holding.unique _) (fun _ => image.mp)
    (fun x p => image.mpr ⟨x,p,rfl⟩) (fun x p y q => (h x p y q).mp)

def Extra (ts : List (List (Event X E))) (f : X → K) :=
  ∃ y∈entries ts, ∀ x∈hits ts, f y≠f x

theorem missing (a : Exact ts f eq) :
    (hits ts).length ∈ used (entries ts) (number ts eq) ↔ Extra ts f := by
  rw [image]
  exact ⟨fun ⟨y,p,z⟩ => ⟨y,p,(fallback a p).mp z⟩,
    fun ⟨y,p,z⟩ => ⟨y,p,(fallback a p).mpr z⟩⟩

theorem outside (a : Exact ts f eq) :
    (hits ts).length ∉ used (hits ts) (number ts eq) := by
  intro h
  obtain ⟨y,p,z⟩ := image.mp h
  exact (fallback a (included p)).mp z y p rfl

theorem classes {n : Nat} (a : Exact ts f eq) :
    n ∈ used (entries ts) (number ts eq) ↔
      n ∈ used (hits ts) (number ts eq) ∨ (n=(hits ts).length ∧ Extra ts f) := by
  classical
  constructor
  · intro h
    obtain ⟨y,p,rfl⟩ := image.mp h
    by_cases v : ∃ x∈hits ts, f y=f x
    · obtain ⟨x,l,e⟩ := v
      exact .inl (image.mpr ⟨x,l,((sameNumber a l p).mpr e).symm⟩)
    have z := fun x l e => v ⟨x,l,e⟩
    exact .inr ⟨(fallback a p).mpr z,y,p,z⟩
  rintro (h|⟨rfl,b⟩)
  · obtain ⟨x,p,rfl⟩ := image.mp h
    exact image.mpr ⟨x,included p,rfl⟩
  exact (missing a).mpr b

#print axioms image
#print axioms equalCount
#print axioms missing
#print axioms outside
#print axioms classes
end Numbering
end Cache
