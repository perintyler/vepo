import JointComponents
namespace Occupancy
namespace Posterior
namespace Combined
open Batch Marginal
open scoped Classical
variable {I X Y Z K C : Type} {is : List I} {obs : I → List X} {key : X → K}
variable {code : X → C} {x y : X} {i j : I}
variable [DecidableEq X]

open Restore
variable {D : Nat} {other : X → Z}

variable [DecidableEq C]

def buildKey (is : List I) (obs : I → List X) (code : X → C) (D : Nat) :=
  label (components (support is obs) (blocks is obs code D))

def testKey (is : List I) (obs : I → List X) (code : X → C) (D : Nat) :=
  feasible is obs (buildKey is obs code D) D

theorem upper (q : 0<D) : top is obs code D (buildKey is obs code D) :=
  (topBlocks q).mpr (united (fun _ m => List.mem_eraseDups.mpr m) (fun _ m _ a => live m a))

theorem lower (q : 0<D) (p : top is obs code D key) :
    refines is obs (buildKey is obs code D) key :=
  finest (fun _ m => List.mem_eraseDups.mpr m) (fun _ m _ a => live m a) ((topBlocks q).mp p)

theorem testKeyLaw (q : 0<D) : testKey is obs code D=true ↔ best is obs code D := by
  rw [testKey,feasibleLaw q]
  exact (commonLaw q (upper q) (fun _ _ p => lower q p)).symm

theorem coarsest (q : 0<D) (h : testKey is obs code D=true) :
    allowed is obs code D (buildKey is obs code D) ∧ top is obs code D (buildKey is obs code D) :=
  ⟨⟨lower q (fun _ _ p => p.1),(feasibleLaw q).mp h⟩,upper q⟩

theorem packed (q : 0<D) (a : allowed is obs code D key)
    {xs : List X} (p : ∀ x∈xs, used is obs x) :
    (Cache.pack (buildKey is obs code D) xs).length≤(Cache.pack key xs).length :=
  length (upper q _ key a) p

theorem agrees (q : 0<D) :
    testKey is obs code D=cutTest is obs code D ∧
    testKey is obs code D=(chooseKey is obs code D).isSome := by
  simp only [Bool.eq_iff_iff,testKeyLaw q,cutTestLaw q,chooseLaw q,iff_self,and_self]

#print axioms coarsest
#print axioms agrees
end Combined
end Posterior
end Occupancy
