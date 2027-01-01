import ComparatorLayout
import RetryTree
namespace Comparator
namespace Search
open Transcript
variable {Q R S A B : Type} {m n b k e lo : Nat} {ds : List Nat}

def outcomes : Nat → Tree Q Bool A → List A
  | _,.stop a => [a]
  | 0,.ask _ _ => []
  | k+1,.ask _ g => outcomes k (g true) ++ outcomes k (g false)

theorem capacity (t : Tree Q Bool A) (k : Nat) : (outcomes k t).length≤2^k := by
  induction t generalizing k with
  | stop a => rw [outcomes];exact Nat.two_pow_pos k
  | ask q g ih =>
    cases k with
    | zero => simp [outcomes]
    | succ k =>
      rw [outcomes,List.length_append,Nat.pow_succ]
      have := ih true k
      have := ih false k
      omega

theorem reaches (t : Tree Q Bool A) (f : Q → Bool) (a : (trace f t).length≤k) :
    readout f t ∈ outcomes k t := by
  induction t generalizing k with
  | stop x => simp [readout,outcomes]
  | ask q g ih =>
    rw [trace,List.length_cons] at a
    cases k with
    | zero => omega
    | succ k =>
      rw [readout,outcomes,List.mem_append]
      cases h : f q
      · exact Or.inr (ih _ (by rw [h] at a;omega))
      exact Or.inl (ih _ (by rw [h] at a;omega))

def chain (liftQ : Q → S) (t : Tree Q R A) (next : A → Tree S R B) : Tree S R B :=
  match t with
  | .stop x => next x
  | .ask q g => .ask (liftQ q) fun r => chain liftQ (g r) next

theorem bindLaw (liftQ : Q → S) (t : Tree Q R A) (next : A → Tree S R B)
    (f : Q → R) (g : S → R) (h : ∀ q, g (liftQ q)=f q) :
    readout g (chain liftQ t next)=readout g (next (readout f t)) ∧
    trace g (chain liftQ t next)=(trace f t).map liftQ ++ trace g (next (readout f t)) := by
  induction t with
  | stop => exact ⟨rfl,rfl⟩
  | ask q u ih =>
    simp only [chain,trace,readout,h,List.map_cons,List.cons_append]
    exact ⟨(ih _).1,congrArg _ (ih _).2⟩

def answer : (ds : List Nat) → Grid ds → Grid ds → Bool
  | [],_,_ => true
  | m::ds,x,y => decide (x.1.val+y.1.val<m+1) && answer ds x.2 y.2

theorem answerLaw (x y : Grid ds) : answer ds x y=true ↔ pass ds y x := by
  induction ds with
  | nil => exact iff_of_true rfl trivial
  | cons m ds ih => simp [answer,pass,cut,ih]

theorem alwaysTrue (x : Grid ds) : answer ds x (origin ds)=true :=
  (answerLaw _ _).mpr (by rw [always];trivial)

def solves (ds : List Nat) (t : Tree (Grid ds) Bool (Grid ds)) (k : Nat) :=
  ∀ x, readout (answer ds x) t=x ∧ (trace (answer ds x) t).length≤k

theorem information {t : Tree (Grid ds) Bool (Grid ds)} (h : solves ds t k) :
    volume ds≤2^k := by
  have p : states ds ⊆ outcomes k t := by
    intro x _
    exact (h x).1 ▸ reaches t _ (h x).2
  rw [← (count ds).2]
  exact Nat.le_trans ((count ds).1.length_le_of_subset p) (capacity t k)

#print axioms information
end Search
end Comparator
