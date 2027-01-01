import PlanRequest
namespace Envelope
namespace ForkPlan
open RankedFork OrderedDepth AuditWalk Leaves
variable {ids xs : Word} {a b i j x y c n m B d k e T : Nat}

open EmitGraph

def emit (r : Recipe) (T : Nat) : Packet :=
  let rows := (List.range' T (r.extra+4)).map fun i => (i,(extension r T).parents i)
  ⟨rows,inputs r T,r.target⟩

variable {r : Recipe} {q : Ask}

theorem emitted : Prints (extension r T) (edges (emit r T)) := by
  intro x y
  have t : x∈List.range' T (r.extra+4) ↔ (extension r T).fresh x := by
    simp [extension,bridge,List.mem_range'_1]
    omega
  simp only [edges,emit,List.mem_flatMap,List.mem_map,Prod.mk.injEq]
  constructor
  · rintro ⟨_,⟨i,w,rfl⟩,j,m,rfl,rfl⟩
    exact ⟨t.mp w,m⟩
  exact fun a => ⟨_,⟨x,t.mpr a.1,rfl⟩,y,a.2,rfl,rfl⟩

theorem rows (v : Valid ids B r) :
    ((emit r T).rows.map Prod.fst).Nodup ∧ (emit r T).rows.length≤7 ∧
      ∀ x∈(emit r T).rows.map Prod.fst, T≤x ∧ x<T+7 := by
  simp only [emit,List.map_map,Function.comp_def,List.length_map,List.length_range']
  have b := v.2.2.2.1
  change (List.map id (List.range' T (r.extra+4))).Nodup ∧ _ ∧
      ∀ x∈List.map id (List.range' T (r.extra+4)), _
  rw [List.map_id]
  refine ⟨List.nodup_range' 1,by omega,?_⟩
  intro x m
  have := List.mem_range'_1.mp m
  omega

theorem matching (h : Below (visible ids) B) (z : World (visible ids) B i)
    (v : Valid ids B r) (u : B≤T) :
    Matches ids (graph ids B i) (extension r T) (edges (emit r T)) := by
  have t := (request h v u).val.val.good
  have b : Bound (visible ids) (expose ids (graph ids B i)) B := by
    rw [model z];exact bounded h
  apply (separated emitted t.legal (sep b t.late)).mpr
  intro x f y w
  exact ((sep b t.late).1 x (edge.mp w).2.1 f).elim

#print axioms emitted
#print axioms rows
#print axioms matching
end ForkPlan
end Envelope
