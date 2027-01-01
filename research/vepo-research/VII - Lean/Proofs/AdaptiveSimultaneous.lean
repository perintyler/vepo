import AdaptiveSupport
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Adaptive

namespace SupportGap
open Sharp
variable {us : List Nat} {p : Plan} {n k : Nat} {g : Energy}

structure Test where
  eval : Energy → Int
  add : ∀ f g, eval (fun x => f x+g x)=eval f+eval g

def mult (n : Nat) (f : Energy) : Energy := fun x => (n : Int)*f x

theorem multiple (q : Test) (n : Nat) (f : Energy) :
    q.eval (mult n f)=n*q.eval f := by
  induction n with
  | zero =>
    have e := q.add (mult 0 f) (mult 0 f)
    simp [show (fun x => mult 0 f x+mult 0 f x)=mult 0 f by funext x;simp [mult]] at e
    omega
  | succ n ih =>
    rw [show mult (n+1) f=(fun x => mult n f x+f x) by
      funext x;simp [mult,Int.add_mul],q.add,ih]
    simp [Int.add_mul]

def totalSize (qs : List Test) (f : Energy) :=
  (qs.map (fun q => (q.eval f).natAbs)).sum

theorem dominates {q : Test} {qs : List Test} (m : q∈qs) (f : Energy) :
    (q.eval f).natAbs≤totalSize qs f := by
  unfold totalSize
  induction qs with
  | nil => simp at m
  | cons r rs ih =>
    rw [List.map_cons,List.sum_cons]
    rcases List.mem_cons.mp m with rfl|h
    · omega
    have := ih h
    omega

theorem prevent {a b : Int} (e : a≠0) (h : b.natAbs<n) : (n : Int)*a+b≠0 := by
  intro z
  have m : (n:Int)*a= -b := by omega
  have p := congrArg Int.natAbs m
  rw [Int.natAbs_mul,Int.natAbs_neg,show (n : Int).natAbs=n by rfl] at p
  have := Nat.le_mul_of_pos_right n (Int.natAbs_pos.mpr e)
  omega

theorem simultaneous (C : Energy → Prop) (zero : C (fun _ => 0))
    (add : ∀ f g, C f → C g → C (fun x => f x+g x)) (qs : List Test)
    (h : ∀ q∈qs, ∃ f, C f ∧ q.eval f≠0) :
    ∃ f, C f ∧ ∀ q∈qs, q.eval f≠0 := by
  have scale (f : Energy) (p : C f) (k : Nat) : C (mult k f) := by
    induction k with
    | zero => rw [show mult 0 f=(fun _ => 0) by funext x;simp [mult]];exact zero
    | succ k ih =>
      rw [show mult (k+1) f=(fun x => mult k f x+f x) by funext x;simp [mult,Int.add_mul]]
      exact add _ _ ih p
  induction qs with
  | nil => exact ⟨_,zero,by simp⟩
  | cons q qs ih =>
    obtain ⟨f,a,b⟩ := ih (fun r m => h r (List.mem_cons_of_mem _ m))
    by_cases e : q.eval f=0
    · obtain ⟨g,u,v⟩ := h q List.mem_cons_self
      let k := totalSize qs g+1
      refine ⟨_,add _ _ (scale f a k) u,fun r m => ?_⟩
      rw [r.add,multiple]
      rcases List.mem_cons.mp m with rfl|m
      · simpa [e] using v
      exact prevent (b _ m) (Nat.lt_succ_of_le (dominates m g))
    exact ⟨_,a,by intro r m;rcases List.mem_cons.mp m with rfl|m;exact e;exact b _ m⟩

#print axioms simultaneous
end SupportGap
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
