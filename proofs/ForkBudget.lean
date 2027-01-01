import ForkEmpty
namespace Envelope
namespace ForkHorizon
open RankedFork AuditWalk ForkClass
variable {ids w hs : Word} {es : Edges} {I : Nat → Prop} {H : Row} {a b x y z c d i B h k m n : Nat}

theorem emptyBound {tests : List Word} (d : ids.Nodup) (t : 2≤k)
    (s : Universal ids B B k tests) : cost 2 ids.length≤tests.length := by
  rw [←price,←List.length_map (f:=project) (as:=tests)]
  apply cheap (clean d (Nat.le_refl 2))
  intro w m
  obtain ⟨x,a,y,b,g,rfl⟩ := typed d m
  apply Classical.byContradiction
  intro f
  have p := s.2 [(x,y)] (dagEdge g) (fun z u => by
    obtain ⟨o,l,_⟩ := s.1 z u
    exact Classical.byContradiction fun j =>
      f ⟨project z,List.mem_map.mpr ⟨z,u,rfl⟩,collapsed g ⟨o,l,j⟩⟩)
  have q := (flatCase unit t).mp p
  exact q x y a b g y ⟨1,a,.step .start List.mem_cons_self⟩ ⟨0,b,.start⟩

theorem emptyOptimum (d : ids.Nodup) (m : Many (visible ids)) (h : Below (visible ids) B)
    (t : 2≤k) :
    (∃ tests, Universal ids B B k tests ∧ tests.length≤n) ↔ cost 2 ids.length≤n := by
  constructor
  · rintro ⟨tests,s,l⟩
    exact Nat.le_trans (emptyBound d t s) l
  intro l
  have v : World (visible ids) B B := ⟨Nat.le_refl _,fun u => Nat.lt_irrefl B (h B u)⟩
  have q := universal d m v (Nat.le_refl 2)
  refine ⟨panel 2 ids,⟨?_,?_⟩,by rwa [price]⟩
  · intro w a
    obtain ⟨o,u,b⟩ := q.1 w a
    exact ⟨o,u,Nat.le_trans b t⟩
  intro es a b
  exact (flatCase unit t).mpr ((flatCase unit (Nat.le_refl 2)).mp (q.2 es a b))

theorem exactBudget (d : ids.Nodup) (m : Many (visible ids)) (h : Below (visible ids) B)
    (v : World (visible ids) B i) (t : 2≤k) :
    (∃ tests, Universal ids B i k tests ∧ tests.length≤n) ↔
      cost (if i<B then k else 2) ids.length≤n := by
  split
  · rename_i r
    exact optimum d m h v.2 r t
  have : i=B := by have := v.1;omega
  subst i
  exact emptyOptimum d m h t

#print axioms emptyBound
#print axioms emptyOptimum
#print axioms exactBudget
end ForkHorizon
end Envelope
