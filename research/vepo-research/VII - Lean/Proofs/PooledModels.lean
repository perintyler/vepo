import PooledTrap
namespace Envelope
namespace ForkPool
open RankedFork AuditWalk Leaves ForkClass KeepTrial
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

open ForkLoss ForkHorizon ForkLimited

structure Space (ids : Word) (B i h x j : Nat) : Prop extends Domain ids B i h where
  spare : 2≤h
  early : j<i
  free : j∉ids
  three : x∈ids ∧ ∃ a∈ids, ∃ b∈ids, a≠x ∧ b≠x ∧ a≠b

def dropEdge (ids : Word) (i x : Nat) :=
  (ids.filter (fun y => y≠x)).map fun a => (a,i)

def addEdges (ids : Word) (B i x j : Nat) :=
  graph ids B i ++ dropEdge ids j x

theorem removed : (a,b)∈dropEdge ids i x ↔ a∈ids ∧ a≠x ∧ b=i := by
  simp [dropEdge]
  grind

theorem added : (a,b)∈addEdges ids B i x j ↔
    (i<B ∧ a∈ids ∧ b=i) ∨ (a∈ids ∧ a≠x ∧ b=j) := by
  rw [addEdges,List.mem_append,RankedFork.edge,removed]

def shape (ids : Word) (es : Edges) (i j : Nat) :=
  ∀ a b, (a,b)∈es → a∈ids ∧ (b=i ∨ b=j)

theorem left : shape ids (dropEdge ids i x) i j := by
  intro a b e
  obtain ⟨u,_,v⟩ := removed.mp e
  exact ⟨u,.inl v⟩

theorem right : shape ids (addEdges ids B i x j) i j := by
  intro a b e
  rcases added.mp e with ⟨_,u,rfl⟩|⟨u,_,rfl⟩
  · exact ⟨u,.inl rfl⟩
  exact ⟨u,.inr rfl⟩

theorem path (s : Space ids B i h x j) (p : shape ids es i j) (r : Walk es a b n) :
    (a=b ∧ n=0) ∨ ((a,b)∈es ∧ n=1) := by
  cases r with
  | start => exact .inl ⟨rfl,rfl⟩
  | step q e =>
    cases q with
    | start => exact .inr ⟨e,rfl⟩
    | step _ f =>
      have v := (p _ _ e).1
      rcases (p _ _ f).2 with rfl|rfl
      · exact (s.invisible v).elim
      exact (s.free v).elim

theorem small (s : Space ids B i h x j) (p : shape ids es i j) : Small ids es i h := by
  refine ⟨?_,[j],s.spare,fun a b e _ => by simpa using (p _ _ e).2,
    fun _ _ e u => (u (p _ _ e).1).elim⟩
  intro a n r
  rcases path s p r with z|⟨e,_⟩
  · exact z.2
  obtain ⟨v,d|d⟩ := p _ _ e
  · exact (s.invisible (d ▸ v)).elim
  exact (s.free (d ▸ v)).elim

#print axioms small
end ForkPool
end Envelope
