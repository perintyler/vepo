import BinaryClassification
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace Alternating
variable {h m k : Nat}

variable {vs : List Nat} {f : Energy} {i j : Nat}

def check (vs : List Nat) (f : Energy) :=
  (guesses vs).all (fun x => decide (f x%2=(f base+count x (slopes f vs))%2))

theorem subsetSlopes (vs : List Nat) (f : Energy) :
    (slopes f vs).map Prod.fst⊆vs := by
  induction vs with
  | nil => simp [slopes]
  | cons i is ih =>
    rw [slopes]
    split
    · exact fun _ m => List.mem_cons_of_mem _ (ih m)
    rw [List.map_cons]
    exact List.cons_subset_cons _ ih

theorem checkLaw (s : Supported vs f) :
    check vs f=true ↔ ∀ x, f x%2=(f base+count x (slopes f vs))%2 := by
  rw [check,List.all_eq_true]
  simp only [decide_eq_true_eq]
  constructor
  · intro h x
    obtain ⟨y,m,e⟩ := guess vs x
    have q : count y (slopes f vs)=count x (slopes f vs) := by
      apply congrArg List.sum
      apply List.map_congr_left
      intro l u
      simp [sat,e _ (subsetSlopes vs f (List.mem_map_of_mem u))]
    specialize h y m
    rwa [q,s y x e] at h
  exact fun h x _ => h x

theorem decision (s : Supported vs f) : check vs f=true ↔ Real f := by
  rw [checkLaw s]
  constructor
  · exact fun h => binaryReal (binary s ⟨_,_,h⟩)
  intro p x
  have g := running s (anyMenu p vs) vs (fun _ m => m) x
  rwa [s (project vs x) x (fun i m => by simp [project,m])] at g

theorem certified (s : Supported vs f) (h : check vs f=true) (x : Bits) :
    let ls := slopes f vs
    let cs := liftFile vs f (f base) ls
    energy (target cs.length) (file cs ls) x =
      costShift (vs++ls.map Prod.fst) (half f (f base) ls)-f base+f x :=
  gain s _ _ ((checkLaw s).mp h) x

def cross : Energy := fun x => if x 0 && x 1 then 1 else 0

theorem oddFails : ¬Real cross := by
  intro p
  have e := anyMenu p [0,1] 0 (by simp) 1 (by simp) base
  exact (by decide : mixed cross 0 1 base %2≠0) e

#print axioms certified
#print axioms decision
#print axioms oddFails
end Alternating
end Residual
end Alignment
end CutModel
