import DoubleTests
namespace Envelope
namespace DoubleQuery
open QueryDAG Transcript Pool
variable {m a b i j k x y n : Nat} {w : Word} {q : Q} {E : Extension}

def last (m : Nat) : Q := (Pool.none,[0,twin m,1])

theorem singleHit (l : 0<m) :
    (observe m a (last m)).2.1 (sink m 1) ↔ a≠1 := by
  have u : Allowed m (last m) := by
    refine ⟨⟨⟨0,fun _ f => f.elim⟩,id,fun _ f => f.elim⟩,fun _ f => f.elim,?_⟩
    simp [Over,last,Pool.none,vis,N,twin]
  rw [observe,ite_eq_left u]
  simp only [last,Pool.same]
  have p : Scalar.privateID m 1 := ⟨by decide,l⟩
  constructor
  · rintro ⟨_,n,b⟩ rfl
    obtain ⟨k,t,r⟩ := down (QueryDAG.visible b) b
    have v := (Scalar.sum.mp t.1).2
    have g := Scalar.score t
    have r : QueryDAG.project m [0,twin m,1]=[0,0,1] := by
      simp [QueryDAG.project,twin,source]
    rw [r] at v g
    simp [Scalar.amount,Scalar.zeros,Scalar.rest,Scalar.floor,Scalar.B,show 1≤m from l] at v g
    omega
  intro z
  obtain ⟨v,b⟩ := (QueryDAG.probe p).mpr z
  exact ⟨v,_,b⟩

open Classical in
noncomputable def push (x : Nat) (p : Prop) (xs : Word) := if p then x::xs else xs

theorem memPush (p : Prop) : i ∈ push j p w ↔ i=j ∧ p ∨ i ∈ w := by
  unfold push;split <;> simp_all

noncomputable def scan (m : Nat) : Nat → Word → Tree Q Result Word
  | 0,out => .stop (out.map (sink m))
  | 1,out => .ask (last m) (fun r => .stop ((push 1 (r.2.1 (sink m 1)) out).map (sink m)))
  | k+2,out => .ask (trial m (k+1) (k+2)) (fun r =>
      scan m k (push (k+1) (r.2.2 (sink m (k+1))) (push (k+2) (r.2.1 (sink m (k+2))) out)))

theorem length (m a k : Nat) (out : Word) :
    (trace (observe m a) (scan m k out)).length = (k+1)/2 := by
  induction k using Nat.strongRecOn generalizing out with
  | ind k ih =>
    match k with
    | 0 => rfl
    | 1 => rfl
    | k+2 =>
      rw [scan,trace,List.length_cons,ih k (by omega)]
      omega

#print axioms length
end DoubleQuery
end Envelope
