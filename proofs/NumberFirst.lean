import NumberDemand
namespace Cache
namespace Numbering
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare Cache.Support Cache.Recode
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {J : Type} {ts : List (List (Event X E))} {eq : X → X → Bool}
  {x y : X} {r : X → J}

theorem coarsest (a : Exact ts f eq) (b : Faithful (corpus ts) f r)
    (p : x∈entries ts) (q : y∈entries ts) (h : r x=r y) :
    number ts eq x=number ts eq y := by
  apply sameIndex
  intro z m
  have l := hit.mp m
  apply Bool.eq_iff_iff.mpr
  rw [a z m x p,a z m y q]
  have s := got.mp p
  have t := got.mp q
  exact ⟨fun v => b.2 z l y t (h.symm.trans (b.1 z l x s v)),
    fun v => b.2 z l x s (h.trans (b.1 z l y t v))⟩

theorem sameNumber (a : Exact ts f eq) (p : x∈hits ts) (q : y∈entries ts) :
    number ts eq y=number ts eq x ↔ f y=f x := by
  constructor
  · intro h
    have u := included p
    have z : number ts eq x < (hits ts).length :=
      List.findIdx_lt_length_of_exists ⟨x,p,(a x p x u).mpr rfl⟩
    have v := List.getElem_mem z
    have e := (List.findIdx_eq (p:=fun j => eq j y) z).mp h
    have w := (List.findIdx_eq (p:=fun j => eq j x) z).mp rfl
    exact ((a _ v _ q).mp e.1).trans ((a _ v _ u).mp w.1).symm
  exact coarsest a ⟨fun _ _ _ _ e => e,fun _ _ _ _ e => e⟩ q (included p)

theorem faithful (a : Exact ts f eq) : Faithful (corpus ts) f (number ts eq) :=
  ⟨fun _ p _ q => (sameNumber a (hit.mpr p) (got.mpr q)).mpr,
    fun _ p _ q => (sameNumber a (hit.mpr p) (got.mpr q)).mp⟩

theorem fallback (a : Exact ts f eq) (p : y∈entries ts) :
    number ts eq y=(hits ts).length ↔ ∀ x∈hits ts, f y≠f x := by
  simp only [number,List.findIdx_eq_length,← Bool.not_eq_true]
  exact ⟨fun h x m e => h x m ((a x m y p).mpr e),
    fun h x m e => h x m ((a x m y p).mp e)⟩

#print axioms coarsest
#print axioms sameNumber
#print axioms faithful
#print axioms fallback
end Numbering
end Cache
