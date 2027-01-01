import ForkDAG
namespace Envelope
namespace ForkHorizon
open RankedFork AuditWalk ForkClass
variable {ids w hs : Word} {es : Edges} {I : Nat → Prop} {H : Row} {a b x y z c d i B h k m n : Nat}

variable {loop : Bool} {T j : Nat}

def point (x y T n : Nat) (j : Nat) :=
  if j=0 then x else if j≤n then T+(j-1) else y

def chain (x y T n : Nat) : Edges :=
  (List.range (n+1)).map fun j => (point x y T n j,point x y T n (j+1))

theorem link : (a,b)∈chain x y T n ↔
    ∃ j, j≤n ∧ point x y T n j=a ∧ point x y T n (j+1)=b := by
  simp [chain,Nat.lt_succ_iff]

theorem route (s : chain x y T n ⊆ es) : Walk es x y (n+1) := by
  have a : ∀ j, j≤n+1 → Walk es x (point x y T n j) j := by
    intro j
    induction j with
    | zero => simpa [point] using (Walk.start (es:=es) (x:=x))
    | succ j ih =>
      intro l
      exact .step (ih (by omega)) (s (link.mpr ⟨j,by omega,rfl,rfl⟩))
  simpa [point,show ¬n+1≤n by omega] using a (n+1) (Nat.le_refl _)

def head (loop : Bool) (x i : Nat) := if loop then i else x

def exampleGraph (ids : Word) (x y i T n : Nat) (loop : Bool) : Edges :=
  ids.map (·,i) ++ chain (head loop x i) y T n

structure Setup (ids : Word) (x y i T : Nat) : Prop where
  low : Below (visible ids) T
  lt : i<T
  inv : i∉ids
  left : x∈ids
  right : y∈ids
  diff : x≠y

theorem edge : (a,b)∈exampleGraph ids x y i T n loop ↔ (a∈ids ∧ b=i) ∨
    ∃ j, j≤n ∧ point (head loop x i) y T n j=a ∧ point (head loop x i) y T n (j+1)=b := by
  simp [exampleGraph,link]
  grind

theorem distance (g : Setup ids x y i T) :
    Walk (exampleGraph ids x y i T n loop) x y (n+1+loop.toNat) := by
  have a : Walk (exampleGraph ids x y i T n loop) x (head loop x i) loop.toNat := by
    cases loop
    · exact .start
    exact .step .start (edge.mpr (.inl ⟨g.left,rfl⟩))
  rw [Nat.add_comm]
  exact join a (route (fun _ t => List.mem_append_right _ t))

#print axioms link
#print axioms distance
end ForkHorizon
end Envelope
