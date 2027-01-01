import RankedHalves
namespace Envelope
namespace RankedFork
open AuditWalk Leaves
variable {I : Nat → Prop} {ids w xs : Word} {a b i j x y c n m B d k e T : Nat} {E : Extension}

open Transcript
variable {ys zs : Word}

abbrev Strategy (I : Nat → Prop) (B : Nat) := Tree (Request I B) (Option Bool) Nat

def Rising (T : Nat) : Strategy I B → Prop
  | .stop _ => True
  | .ask q next => Ballot.Later T q ∧ ∃ U, T≤U ∧ (∀ x, q.val.val.extension.fresh x → x<U) ∧
      ∀ b, Rising U (next b)

def Solved (I : Nat → Prop) (B : Nat) (xs : Word) (e k T : Nat) :=
  ∃ t : Strategy I B, Rising T t ∧ ∀ p : Policies I B, ∀ i∈xs,
    Retry.Robust (bit p i) i t e k

theorem trivialPlan (d : xs.length≤1) : Solved I B xs e k T := by
  cases xs with
  | nil => exact ⟨.stop 0,trivial,by simp⟩
  | cons i xs =>
    have : xs=[] := List.eq_nil_of_length_eq_zero (by rw [List.length_cons] at d;omega)
    subst xs
    exact ⟨.stop i,trivial,by simp [Retry.Robust]⟩

theorem join (q : Request I B) (l : Ballot.Later T q)
    (left : ∀ i∈ys, ∀ p : Policies I B, bit p i q=false)
    (right : ∀ i∈zs, ∀ p : Policies I B, bit p i q=true)
    (a : ∀ U, Solved I B ys e k U) (b : ∀ U, Solved I B zs e k U)
    (c : 0<e → ∀ U, Solved I B (ys++zs) (e-1) k U) :
    Solved I B (ys++zs) e (k+1) T := by
  obtain ⟨d,m⟩ := q.val.val.good.legal.1
  obtain ⟨s,v,r⟩ := a (d+T)
  obtain ⟨t,w,z⟩ := b (d+T)
  have miss : ∃ f : Strategy I B, Rising (d+T) f ∧ (0<e → ∀ p : Policies I B,
      ∀ i∈ys++zs, Retry.Robust (bit p i) i f (e-1) k) := by
    by_cases u : 0<e
    · obtain ⟨f,h,a⟩ := c u (d+T)
      exact ⟨f,h,fun _ => a⟩
    exact ⟨.stop 0,trivial,fun x => (u x).elim⟩
  obtain ⟨f,h,a⟩ := miss
  refine ⟨.ask q (fun
    | none => f
    | some true => t
    | some false => s),⟨l,d+T,by omega,fun _ y => Nat.lt_of_lt_of_le (m _ y) (by omega),
      by rintro (_|(_|_)) <;> assumption⟩,?_⟩
  intro p i y
  rw [Retry.Robust]
  refine ⟨?_,fun u => a u p i y⟩
  rcases List.mem_append.mp y with u|u
  · rw [left i u p]
    exact r _ _ u
  rw [right i u p]
  exact z _ _ u

#print axioms join
end RankedFork
end Envelope
