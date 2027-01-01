import PairwisePins
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

def letter (i : Nat) : Site := ⟨i,[a],[b]⟩
def switchSites : List Site := [letter 1,letter 0,letter 2,letter 0,⟨1,[b],[a]⟩]
def crossing := energy [a,b] switchSites

theorem exampleLaw (x : Bits) : crossing x=if x 1 && (x 0==x 2) then 5 else 3 := by
  rw [crossing,energy,dist,← fastLaw]
  simp only [switchSites,renderStep,Site.word,letter,show render [] x=[] by rfl]
  cases x 0 <;> cases x 1 <;> cases x 2 <;> rfl

def byBranch (v : Bits) : Bits := fun i => if i=0 then v 2 else false
def simple : File := ⟨0,1,fun l r => if r && !l then 5 else 3⟩

theorem recoded (v : Bits) :
    recode (residual crossing [2] v) (byBranch v)=price [simple] := by
  funext x
  rw [recode,residual,exampleLaw]
  simp [simple,price,force,flipBits,byBranch]
  cases v 2 <;> cases x 0 <;> cases x 1 <;> rfl

theorem independent (v : Bits) : Switchable (residual crossing [2] v) := by
  refine ⟨byBranch v,?_⟩
  rw [recoded,criterion]
  intro p m n
  have e : p=(0,1) := by simpa [keys,key,simple] using m
  subst p
  decide

theorem conflict : ¬∃ s, ∀ v, Submod (recode (residual crossing [2] v) s) := by
  intro h
  have p := (commonLaw (energySupport [a,b] switchSites)).mp h
  have d (x : Bits) (u : mixed crossing 0 1 x≠0) :
      Walk (delete (required (switchSites.map Site.i) crossing) [2]) 0 1
        (decide (0<mixed crossing 0 1 x)) :=
    .step ⟨by decide,by decide,by decide,by decide,x,u,rfl⟩
  have i : mixed crossing 0 1 base= -2 := by simp [mixed,corner,exampleLaw,base]
  have j : mixed crossing 0 1 (fun _ => true)=2 := by simp [mixed,corner,exampleLaw]
  have u := uniqueParity p (d base (by omega)) (d (fun _ => true) (by omega))
  simp [i,j] at u

#print axioms independent
#print axioms conflict
end PairwiseCost
end Residual
end Alignment
end CutModel
