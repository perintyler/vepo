import LeafKeep
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Adaptive
namespace LeafCount
open Sharp SupportGap Triples.Rewards
variable {us : List Nat} {p q : Plan} {n k d : Nat} {g : Energy}

theorem validRoutes (a : Fresh p) (h : ∀ v, Ready (residual f (route v p) v)) :
    Valid f p := by
  induction p generalizing f with
  | leaf =>
    have z : residual f [] base=f := by
      funext x;rw [residual,show force [] base x=x by funext i;simp [force]]
    exact z ▸ (show Ready (residual f [] base) from h base)
  | ask i l r u w =>
    obtain ⟨b,c,e,g⟩ := parts a
    refine ⟨u e (fun v => ?_),w g (fun v => ?_)⟩
    · rw [afterPin]
      simpa [route,setAt,follow b] using h (setAt v i false)
    rw [afterPin]
    simpa [route,setAt,follow c] using h (setAt v i true)

theorem fewFull (m : D⊆vs) (z : D.Nodup) (e : vs.length-2≤D.length) : Few vs D := by
  apply Classical.byContradiction
  intro h
  obtain ⟨i,a,b⟩ := extra h 0
  obtain ⟨j,c,d⟩ := extra h i
  obtain ⟨k,g,t⟩ := third h j i
  have r : (k::j::i::D).Nodup :=
    List.nodup_cons.mpr ⟨t,List.nodup_cons.mpr ⟨d,List.nodup_cons.mpr
      ⟨fun q => b (List.mem_cons_of_mem _ q),z⟩⟩⟩
  have := r.length_le_of_subset (show k::j::i::D⊆vs by simp [List.cons_subset,a,c,g,m])
  simp only [List.length_cons] at this
  omega

def clip : Nat → Plan → Plan
  | 0, _ => .leaf
  | _+1, .leaf => .leaf
  | k+1, .ask i l r => .ask i (clip k l) (clip k r)

theorem clipped (a : Fresh p) (k : Nat) :
    Fresh (clip k p) ∧ queries (clip k p)⊆queries p ∧
      depth (clip k p)=min k (depth p) ∧
      ∀ x, route x (clip k p)=(route x p).take k := by
  induction k generalizing p with
  | zero => simp [clip,Fresh,queries,depth,route]
  | succ k ih =>
    cases p with
    | leaf => simp [clip,Fresh,queries,depth,route]
    | ask i l r =>
      obtain ⟨u,b,e,g⟩ := parts a
      obtain ⟨c,d,s,h⟩ := ih e
      obtain ⟨y,m,w,t⟩ := ih g
      rw [clip,queries,queries,Fresh,depth,depth,s,w]
      refine ⟨⟨?_,c,y⟩,List.cons_subset_cons _ (List.append_subset.mpr
        ⟨d.trans (List.subset_append_left ..),m.trans (List.subset_append_right ..)⟩),by omega,?_⟩
      · exact fun q => (List.mem_append.mp q).elim (fun z => u (d z)) (fun z => b (m z))
      intro x
      cases q : x i <;> simp [route,q,h,t]

#print axioms clipped
end LeafCount
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel
