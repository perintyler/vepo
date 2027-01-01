import JointTables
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

def compares [DecidableEq K] (is : List I) (obs : I → List X) (key : X → K) (code : X → C) :=
  let xs := support is obs
  xs.all (fun x => xs.all (fun y => decide (key x=key y → code x=code y)))

theorem comparesLaw [DecidableEq K] :
    compares is obs key code=true ↔ refines is obs key code := by
  simp only [compares,support,List.all_eq_true,List.mem_eraseDups,decide_eq_true_eq,refines,used]

def candidates (is : List I) (obs : I → List X) (code : X → C) (D : Nat) :=
  (options is obs).filter (fun t => compares is obs t code && feasible is obs t D)

theorem memberLaw {t : X → Option X} (q : 0<D) :
    t∈candidates is obs code D ↔ t∈options is obs ∧ allowed is obs code D t := by
  rw [candidates,List.mem_filter,Bool.and_eq_true,comparesLaw,feasibleLaw q]
  rfl

theorem represents (q : 0<D) (p : allowed is obs code D key) :
    ∃ t∈candidates is obs code D, refines is obs key t ∧ refines is obs t key := by
  obtain ⟨t,m,h,r⟩ := table is obs key
  exact ⟨t,(memberLaw q).mpr ⟨m,chain r p.1,transport q h r p.2⟩,h,r⟩

def winners (is : List I) (obs : I → List X) (code : X → C) (D : Nat) :=
  let cs := candidates is obs code D
  cs.filter (fun t => cs.all (fun k => compares is obs k t))

theorem winnersLaw {t : X → Option X} (q : 0<D) :
    t∈winners is obs code D ↔
      t∈candidates is obs code D ∧ top is obs code D t := by
  simp only [winners,List.mem_filter,List.all_eq_true,comparesLaw]
  apply and_congr_right
  intro _
  constructor
  · intro h Z other p
    obtain ⟨u,m,a,_⟩ := represents q p
    exact chain a (h u m)
  intro h u m
  exact h _ u ((memberLaw q).mp m).2

#print axioms winnersLaw
end Combined
end Posterior
end Occupancy
