import SuffixSlope
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

variable {f : Bits → Int} {i j : Nat} {vs : List Nat} {x y : Bits} {tag : Nat → Nat}

abbrev Term := Nat × (Bits → Int)

def Within (vs : List Nat) (tag : Nat → Nat) (p : Term) :=
  ∀ x y : Bits, (∀ k∈vs, tag p.1=tag k → x k=y k) → p.2 x=p.2 y

def combine (ps : List Term) (x : Bits) := (ps.map (fun p => p.2 x)).sum

def Additive (vs : List Nat) (f : Bits → Int) (tag : Nat → Nat) :=
  ∃ c : Int, ∃ ps : List Term, (∀ p∈ps, Within vs tag p) ∧
    ∀ x, f x=c+combine ps x

def project (us : List Nat) (x : Bits) : Bits :=
  fun k => if k∈us then x k else false

def part (f : Bits → Int) (i : Nat) (us : List Nat) (x : Bits) :=
  if i∈us then 0 else if x i then marginal f i (project us x) else 0

def expand (f : Bits → Int) : List Nat → List Term
  | [] => []
  | i::us => (i,part f i us)::expand f us

theorem projectStep (us : List Nat) (i : Nat) (x : Bits) :
    project (i::us) x=setAt (project us x) i (x i) := by
  funext k
  by_cases e : k=i <;> simp [setAt,project,e]

theorem telescope (f : Bits → Int) (us : List Nat) (x : Bits) :
    f (project us x)=f (fun _ => false)+combine (expand f us) x := by
  induction us with
  | nil => simp [combine,expand]; rfl
  | cons i us ih =>
    rw [projectStep,expand]
    change _=f _+(part f i us x+combine (expand f us) x)
    by_cases e : i∈us
    · have a : setAt (project us x) i (x i)=project us x := by
        funext k
        by_cases b : k=i <;> simp [setAt,project,b,e]
      rw [a,ih]
      simp [part,e]
    have a : setAt (project us x) i false=project us x := by
      funext k
      by_cases b : k=i <;> simp [setAt,project,b,e]
    cases b : x i <;> simp [part,e,b,marginal,a] <;> omega

theorem partsLocal (s : Supported vs f) (r : Respects vs f tag)
    (us : List Nat) (h : us⊆vs) : ∀ p∈expand f us, Within vs tag p := by
  induction us with
  | nil => simp [expand]
  | cons i us ih =>
    intro p m
    rw [expand] at m
    rcases List.mem_cons.mp m with rfl|b
    · intro a b u
      have l := h List.mem_cons_self
      have e := localSlope (x:=project us a) (y:=project us b) s r l
        (fun k q g => by simp [project,u k q g])
      change part f i us a=part f i us b
      rw [part,part,e,u i l rfl]
    exact ih (fun _ d => h (List.mem_cons_of_mem _ d)) _ b

theorem sufficient (s : Supported vs f) (r : Respects vs f tag) : Additive vs f tag := by
  refine ⟨f (fun _ => false),_,partsLocal s r vs (fun _ h => h),fun x => ?_⟩
  exact (s x (project vs x) (fun k p => by simp [project,p])).trans (telescope ..)

#print axioms sufficient
end Residual
end Alignment
end CutModel
