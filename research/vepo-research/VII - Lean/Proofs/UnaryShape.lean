import BinaryCompile
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace Unary
variable {vs : List Nat} {f g : Energy} {k : Int}

def mag (z : Int) := if z<0 then -z else z

def Flat (vs : List Nat) (g : Energy) :=
  ∀ i∈vs, ∀ j∈vs, ∀ x, mixed g i j x=0

def Absolute (vs : List Nat) (f : Energy) (k : Int) :=
  ∃ g, Supported vs g ∧ Flat vs g ∧ ∀ x, mag (g x)=k+f x

def One (f : Energy) (k : Int) :=
  ∃ (c : Letter) (n : Nat) (ss : List Site),
    (∀ x, render ss x=List.replicate (render ss x).length c) ∧
    ∀ x, energy (List.replicate n c) ss x=k+f x

theorem matchScore (c : Letter) (m n : Nat) :
    score (List.replicate m c) (List.replicate n c)=min m n := by
  induction m generalizing n with
  | zero => simp [score]
  | succ m ih =>
    cases n with
    | zero => simp [Alternating.noneRight]
    | succ n =>
      rw [List.replicate_succ,List.replicate_succ,Alternating.same,ih]
      omega

theorem oneCost {c : Letter} {n : Nat} {ss : List Site}
    (x : Bits) (h : render ss x=List.replicate (render ss x).length c) :
    energy (List.replicate n c) ss x=mag ((render ss x).length-(n : Int)) := by
  rw [energy,value,h,matchScore,List.length_replicate,List.length_replicate,mag]
  split <;> omega

theorem projectCorner {i j : Nat} (p : i∈vs) (q : j∈vs) (a b : Bool) (x : Bits) :
    project vs (corner i j a b x)=corner i j a b (project vs x) := by
  funext l
  by_cases e : l=i
  · subst l; simp [project,corner,p]
  by_cases d : l=j
  · subst l; simp [project,corner,q,e]
  simp [project,corner,e,d]

theorem forward (s : Supported vs f) (r : One f k) : Absolute vs f k := by
  obtain ⟨c,n,ss,h,u⟩ := r
  let g : Energy := fun x => (render ss (project vs x)).length-(n : Int)
  refine ⟨g,?_,?_,?_⟩
  · intro x y e
    have a : project vs x=project vs y := by
      funext i;by_cases b : i∈vs <;> simp [project,b,e]
    simp only [g,a]
  · intro i p j q x
    have d := lengths ss i j (project vs x)
    simp only [mixed,g,projectCorner p q] at d ⊢
    omega
  intro x
  rw [← s (project vs x) x (fun i m => by simp [project,m]),← u,oneCost _ (h _)]

#print axioms forward
end Unary
end Residual
end Alignment
end CutModel
