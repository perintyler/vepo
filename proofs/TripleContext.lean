import TripleBreadth
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Triples
variable {k n : Nat} {us : List Nat} {g : Energy}

variable {es : Graph} {A B e : SetList}

def context (vs : List Nat) (f : Energy) (x : Bits) : Signs :=
  fun i j b => i∈vs ∧ j∈vs ∧ mixed f i j x≠0 ∧ b=decide (0<mixed f i j x)

theorem atSlice (a : Pairwise (residual f D v)) (vs : List Nat) :
    required vs (residual f D v)=delete (context vs f v) D := by
  funext i j b
  apply propext
  by_cases p : i∈D
  · simp [required,heldLeft p,delete,p]
  by_cases q : j∈D
  · simp [required,heldRight q,delete,q]
  have h (x : Bits) : mixed (residual f D v) i j x=mixed f i j v := by
    rw [Adaptive.Sharp.baseDiff a x v,intact p q,
      show force D v v=v by funext k;simp [force]]
  simp [required,h,delete,context,p,q]

theorem canSwitch (s : Supported vs f) (h : Pairwise f) :
    Switchable f ↔ Balanced (required vs f) := by
  refine ⟨obstruction s,fun u => ?_⟩
  obtain ⟨w,b⟩ := (PairwiseCost.switchLaw s).mpr u
  have z : Pairwise (recode f w) := by
    apply (representation (flipSupport s w)).mpr
    intro i _ j _ x
    rw [mixedFlip,mixedFlip,Adaptive.Sharp.baseDiff h (flipBits w x) (flipBits w base)]
  obtain ⟨r,g⟩ := (Adaptive.Sharp.ready ⟨z,b⟩).2
  refine ⟨fun i => w i ^^ r i,?_⟩
  have e : recode (recode f w) r=recode f (fun i => w i ^^ r i) := by
    funext x
    unfold recode
    apply congrArg f
    funext k;simp [flipBits]
  rwa [← e]

theorem exactPins (s : Supported vs f) :
    All f D ↔ Hits vs f D ∧ ∀ v, Balanced (delete (context vs f v) D) := by
  have g (v) : Supported vs (residual f D v) :=
    fun x y e => s _ _ (fun k m => by simp [force,e k m])
  rw [← hitLaw s]
  constructor
  · intro h
    exact ⟨fun v => (h v).1,fun v => by
      rw [← atSlice (h v).1]
      exact obstruction (g v) (h v).2⟩
  rintro ⟨p,q⟩ v
  exact ⟨p v,(canSwitch (g v) (p v)).mpr (by rw [atSlice (p v)];exact q v)⟩

#print axioms exactPins
end Triples
end PairwiseCost
end Residual
end Alignment
end CutModel
