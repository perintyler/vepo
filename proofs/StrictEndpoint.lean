import StopAtEntry
namespace Envelope
namespace Duel
open Winners Copies
variable {H G : Row} {I : Nat → Prop} {w ids left right : Word} {T U : Table}
  {B i j x y c n : Nat}

namespace Endpoint
open Leaves Prune
def V (x : Nat) := x=1 ∨ x=2
/-- Strict old paths. Vertex 2 has edges to 0 and 3, then 3→1→0.
    The short graph also has an edge 2→1. -/
def graph (short : Bool) : Row := fun x c n =>
  (V x ∧ c=0 ∧ n=1) ∨
  (x=2 ∧ ((c=3 ∧ n=1) ∨ (c=1 ∧ (n=2 ∨ short=true ∧ n=1)) ∨
    (c=0 ∧ (n=3 ∨ short=true ∧ n=2))))

theorem bounded (s) : Bound V (graph s) 4 := by
  constructor
  · unfold V;intros;omega
  intro x c n p
  unfold graph V at *
  omega

theorem root (s : Bool) (o : Over V w) : Best (graph s) w 0 w.length := by
  have t : Sum (graph s) w 0 w.length := by
    induction w with
    | nil => rfl
    | cons x w ih =>
      exact ⟨1,w.length,.inl ⟨o x (by simp),rfl,rfl⟩,
        ih (fun _ m => o _ (List.mem_cons_of_mem _ m)),by simp;omega⟩
  refine ⟨t,fun d m h => ?_⟩
  have low : ∀ v k, Sum (graph s) v d k → v.length ≤ k := by
    intro v
    induction v with
    | nil => simp
    | cons x v ih =>
      rintro k ⟨i,j,b,e,rfl⟩
      have := ih _ e
      rw [List.length_cons]
      unfold graph at b
      omega
  have := low _ _ h
  unfold Before;omega

theorem equal : Substitutable V (graph true) (graph false) := by
  apply (history (bounded _) (bounded _)).mpr
  constructor
  · intro x y ix iy
    unfold V at ix iy
    rcases ix with rfl|rfl <;> rcases iy with rfl|rfl <;> simp [Reach,graph,V]
  intro w o _ c n
  have aux (s : Bool) : Best (graph s) w c n ↔ c=0 ∧ n=w.length := by
    constructor
    · exact fun t => unique t (root s o)
    rintro ⟨rfl,rfl⟩
    exact root s o
  rw [aux,aux]

def next (s : Bool) := Literal V (bud 4 1) (graph s)

theorem pair (s : Bool) :
    Sum (next s) [2,4] c n ↔
      (c=0 ∧ (n=3 ∨ n=5 ∨ s=true ∧ n=4)) ∨
      (c=1 ∧ (n=3 ∨ s=true ∧ n=2)) := by
  have r : ∀ c m, next s 2 c m ↔ graph s 2 c m := by
    intro j m
    have f : ¬ (bud 4 1).fresh 2 := by simp [bud,grow,Prune.empty]
    simp [next,Literal,f,oldBud (bounded s) (show V 2 from .inr rfl)]
  have step (c n) : next s 4 c n ↔
      (c=4 ∧ n=0) ∨ (c=1 ∧ n=1) ∨ c=0 ∧ n=2 := by
    unfold next
    rw [newRow (bounded s) (show V 1 from .inl rfl)]
    simp [graph,V]
    grind
  simp only [Sum,r,step,graph,V]
  constructor
  · rintro ⟨a,b,t,⟨i,j,p,q,e⟩,g⟩;grind
  rintro (⟨rfl,h⟩|⟨rfl,h⟩)
  · exact ⟨n-2,2,by grind,⟨2,0,by omega,rfl,rfl⟩,by omega⟩
  exact ⟨n-1,1,by grind,⟨1,0,by omega,rfl,rfl⟩,by omega⟩

theorem split : Picks (next true) [2,4] 1 ∧ Picks (next false) [2,4] 0 := by
  refine ⟨⟨by decide,2,(pair _).mpr (by simp),fun d m t => ?_⟩,
    ⟨by decide,3,(pair _).mpr (by simp),fun d m t => ?_⟩⟩ <;>
    rw [pair] at t <;> simp [Before] at * <;> omega

#print axioms equal
#print axioms split
end Endpoint
end Duel
end Envelope
