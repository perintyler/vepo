import GateCut
namespace Envelope
namespace CoverDAG
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover

open Rewire Rewire.Geometry
variable {on : Bool}

theorem start (w : Word) (a : Nat) : gate w a true=menu w true := by
  funext i j d
  simp [gate]

theorem drop (q : Sum (gate w a false) v c n) : Sum (menu w true) v c n := by
  induction v generalizing n with
  | nil => exact q
  | cons x v ih =>
    obtain ⟨i,j,t,u,rfl⟩ := q
    exact ⟨_,_,t.1,ih u,rfl⟩

theorem stay (q : Sum (menu w true) v c n) (t : c≠center w) :
    Sum (gate w a false) v c n := by
  induction v generalizing n with
  | nil => exact q
  | cons x v ih =>
    obtain ⟨i,j,p,u,rfl⟩ := q
    exact ⟨_,_,⟨p,.inr (.inr t)⟩,ih u,rfl⟩

theorem sameScore (s : v⊆w) (z : ¬Ratio v w) :
    Exact (gate w a true) (gate w a false) v := by
  rw [start]
  have keepBest : ∀ i j, Best (menu w true) v i j → Best (gate w a false) v i j := by
    intro i j b
    exact ⟨stay b.1 (fun e => z (forced s (e ▸ b))),fun _ _ r => b.2 _ _ (drop r)⟩
  intro i j
  refine ⟨keepBest i j,fun b => ?_⟩
  obtain ⟨x,t,u⟩ := attain (drop b.1)
  obtain ⟨rfl,rfl⟩ := unique b (keepBest _ _ u)
  exact u

theorem separateScore (m : Mixed w) (p : a∈w) :
    ¬Exact (gate w a true) (gate w a false) w := by
  rw [start]
  intro e
  obtain ⟨_,q⟩ := Copies.common ((e _ _).mp (hit m)).1 _ p
  simp [gate] at q

#print axioms sameScore
#print axioms separateScore
end CoverDAG
end Envelope
