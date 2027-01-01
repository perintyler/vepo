import SuffixRun
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

variable {A : Type} [DecidableEq A]

def outputs (f : Site → Bool → A → A) (nil : A) (ss : List Site) :=
  (run f nil [] ss).map Prod.snd

theorem outputsLaw (f : Site → Bool → A → A) (nil : A) (ss : List Site) (a : A) :
    a∈outputs f nil ss ↔ ∃ x, fold f nil ss x=a := by
  constructor
  · intro h
    obtain ⟨v,m,rfl⟩ := List.mem_map.mp h
    obtain ⟨x,rfl⟩ := (reachable ..).mp m
    exact ⟨_,rfl⟩
  rintro ⟨x,rfl⟩
  exact List.mem_map.mpr ⟨_,(reachable ..).mpr ⟨x,rfl⟩,rfl⟩

def single (t : Word) (s : Site) (b : Bool) := prepend t (s.word b)

theorem renderStep (s : Site) (ss : List Site) (x : Bits) :
    render (s::ss) x=s.word (x s.i)++render ss x := rfl

theorem singleLaw (ss : List Site) (t : Word) (x : Bits) :
    fold (single t) (table t []) ss x=table t (render ss x) := by
  induction ss with
  | nil => rfl
  | cons s ss ih => rw [fold,ih,single,extend,renderStep]

def rows (t : Word) (ss : List Site) :=
  outputs (single t) (table t []) ss

theorem rowsLaw (t : Word) (ss : List Site) (v : List Nat) :
    v∈rows t ss ↔ ∃ x, table t (render ss x)=v := by
  simp only [rows,outputsLaw,singleLaw]

def repeated : List Site := [⟨0,[],[none]⟩,⟨0,[],[none]⟩]
def independent : List Site := [⟨0,[],[none]⟩,⟨1,[],[none]⟩]

theorem copiesMatter : [1,1,0]∉rows [none,none] repeated ∧
    [1,1,0]∈rows [none,none] independent := by decide

#print axioms rowsLaw
#print axioms copiesMatter
end Residual
end Alignment
end CutModel
