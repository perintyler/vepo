import PairwiseConflict
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

def hold (D : SetList) (v : Bits) (d : Site) : Site :=
  if d.i∈D then ⟨d.i,d.word (v d.i),d.word (v d.i)⟩ else d

def frozen (ss : List Site) (D : SetList) (v : Bits) := ss.map (hold D v)

theorem holdLaw (d : Site) (D : SetList) (v x : Bits) :
    (hold D v d).word (x (hold D v d).i)=d.word (force D v x d.i) := by
  by_cases p : d.i∈D
  · rw [hold,ite_eq_left p]
    simp only [force,ite_eq_left p]
    cases x d.i <;> rfl
  simp [hold,force,p]

theorem frozenLaw (ss : List Site) (D : SetList) (v x : Bits) :
    render (frozen ss D v) x=render ss (force D v x) := by
  induction ss with
  | nil => rfl
  | cons d ss ih =>
    rw [show frozen (d::ss) D v=hold D v d::frozen ss D v from rfl,
      renderStep,holdLaw,ih,renderStep]

theorem energyLaw (ss : List Site) (D : SetList) (v : Bits) :
    energy t (frozen ss D v)=residual (energy t ss) D v := by
  funext x
  rw [residual,energy,energy,frozenLaw]

def Ready (f : Energy) := Pairwise f ∧ Switchable f
def All (f : Energy) (D : SetList) := ∀ v, Ready (residual f D v)

def enabled (t : Word) (ss : List Site) (D : SetList) :=
  (worlds D).all fun v => (network t (frozen ss D v)).isSome

theorem readyLaw :
    enabled t ss D=true ↔ All (energy t ss) D := by
  simp only [enabled,List.all_eq_true,switchTest,energyLaw,All,Ready]
  constructor
  · intro h x
    obtain ⟨v,m,p⟩ := coversPins D x
    have g : residual (energy t ss) D x=residual (energy t ss) D v := by
      funext y
      have e : force D x y=force D v y := by
        funext k; by_cases q : k∈D <;> simp [force,q]
        exact p k q
      rw [residual,residual,e]
    rw [g]
    exact h v m
  exact fun h v _ => h v

#print axioms readyLaw
end PairwiseCost
end Residual
end Alignment
end CutModel
