import PowerCount
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

namespace Seed
variable {Z Y : Type} {obs : I → List X} {accept : I → Y → Prop} {a g n : Nat}
variable {seeds : List Z} {est : X → Z → Y}

open Stop.Sharp Stop.Many
variable {target : I → Int} {b : Nat}

namespace Powers
variable {us : List X} {js : List I}

def words (obs : I → List X) (n : Nat) (i : I) := draws (obs i) n

theorem sub (is : List I) (obs : I → List X) (n : Nat) :
    keys is (words obs n)⊆draws (keys is obs) n := by
  intro l m
  obtain ⟨i,p,r⟩ := List.mem_flatMap.mp ((member _ _).mp m)
  exact drawn.mpr ⟨(drawn.mp r).1,(drawn.mp r).2.trans (covers p obs)⟩

variable [DecidableEq X]

theorem covered (is : List I) (s : I → Prop) (obs : I → List X) (n : Nat) :
    supply is (known (words obs n)) s (keys is (words obs n))=
      count obs n (is.filter (fun i => decide (s i))) (keys is obs) := by
  rw [supply,countLaw (unique is obs),subsetAdd (unique is _) (drawUnique (unique is obs) n)
    (sub is obs n)]
  apply addExt
  intro l _
  have k : anyHit obs n (is.filter (fun i => decide (s i))) l ↔
      touches is (known (words obs n)) s l := by
    simp only [anyHit,touches,known,words,List.mem_filter,decide_eq_true_eq,and_assoc]
  rw [k]
  by_cases e : l∈keys is (words obs n)
  · rw [ite_eq_left e]
  have p : ¬touches is (known (words obs n)) s l := by
    rintro ⟨i,m,_,t⟩
    exact e (covers m (words obs n) t)
  simp [e,bit,p]

def fast (is : List I) (obs : I → List X) (n a g : Nat) :=
  let us := collect (is.flatMap obs)
  (subsets is).all (fun js => decide
    (add js (fun i => (a:Int)*((obs i).length:Int)^n)≤g*count obs n js us))

theorem testLaw (d : is.Nodup) (obs : I → List X) (n a g : Nat) :
    fast is obs n a g=true ↔ enough is (words obs n) a g := by
  simp only [fast,List.all_eq_true,decide_eq_true_eq,collectEq]
  rw [allMasks d]
  unfold enough
  have e : amount (words obs n) a=(fun i => (a:Int)*((obs i).length:Int)^n) := by
    funext i
    rw [amount,words,Mean.count]
  simp only [covered,demand,e]
  rfl

#print axioms testLaw
end Powers
end Seed
end Hall
end Occupancy
