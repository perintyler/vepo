import LayerSharp
namespace Envelope
namespace WalkLayers
open AuditWalk
variable {es gs lo hi : Edges} {ids w : Word} {x y z n m k c : Nat} {ds : Sheet}

def Through (es : Edges) (x n : Nat) (ds : Sheet) :=
  ∀ y m, (y,m)∈ds ↔ Short es x y m ∧ m≤n

def next (es : Edges) (ds : Sheet) (n : Nat) :=
  ((es.filter fun e => decide ((e.1,n)∈ds ∧ e.2∉ds.map Prod.fst)).map Prod.snd).eraseDups

theorem known (a : Through es x n ds) :
    y∈ds.map Prod.fst ↔ ∃ m, m≤n ∧ Walk es x y m := by
  constructor
  · intro t
    obtain ⟨⟨_,m⟩,e,rfl⟩ := List.mem_map.mp t
    obtain ⟨p,b⟩ := (a _ _).mp e
    exact ⟨m,b,p.1⟩
  rintro ⟨m,b,p⟩
  obtain ⟨k,w,v⟩ := least (show ∃ k, Walk es x y k from ⟨m,p⟩)
  exact List.mem_map.mpr ⟨(y,k),(a _ _).mpr ⟨⟨w,v⟩,Nat.le_trans (v m p) b⟩,rfl⟩

theorem nextLaw (a : Through es x n ds) : y∈next es ds n ↔ Short es x y (n+1) := by
  rw [next,List.mem_eraseDups,List.mem_map]
  constructor
  · rintro ⟨⟨z,y⟩,u,rfl⟩
    obtain ⟨e,t⟩ := List.mem_filter.mp u
    obtain ⟨p,f⟩ := of_decide_eq_true t
    refine ⟨.step ((a z n).mp p).1.1 e,fun k w => ?_⟩
    exact Nat.lt_of_not_ge (fun j => f ((known a).mpr ⟨k,j,w⟩))
  intro p
  obtain ⟨z,v,e⟩ := predecessor p
  refine ⟨(z,y),List.mem_filter.mpr ⟨e,decide_eq_true ⟨(a z n).mpr ⟨v,Nat.le_refl _⟩,?_⟩⟩,rfl⟩
  intro t
  obtain ⟨m,b,u⟩ := (known a).mp t
  have := p.2 m u
  omega

theorem doneLaw (a : Through es x n ds) : next es ds n=[] ↔ Lists es x ds := by
  rw [List.eq_nil_iff_forall_not_mem]
  simp only [nextLaw a]
  constructor
  · intro t y m
    rw [a]
    refine ⟨And.left,fun p => ⟨p,?_⟩⟩
    apply Nat.le_of_not_gt
    intro e
    obtain ⟨z,u⟩ := earlier p e
    exact t z u
  intro t y p
  have := ((a _ _).mp ((t _ _).mpr p)).2
  omega

#print axioms nextLaw
#print axioms doneLaw
end WalkLayers
end Envelope
