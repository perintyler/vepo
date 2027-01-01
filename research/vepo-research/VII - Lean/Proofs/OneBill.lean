import OneCyclic
namespace Envelope
namespace ForkOne
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

open EmitGraph

theorem addOne (f : Nat → Nat) (w : Word) :
    (w.map (fun x => f x+1)).sum=(w.map f).sum+w.length := by
  induction w with
  | nil => simp
  | cons x w ih =>
    rw [List.map_cons,List.map_cons,List.sum_cons,List.sum_cons,ih,List.length_cons]
    omega

theorem edgeCount :
    (edges (emit ids w T i)).length=
      2+ids.length+ids.length*3+(edges (ForkPool.emit ids w T i)).length+w.length := by
  let f := fun x => (ids.filter fun y => y≠x).length
  have a : (edges (ForkPool.emit ids w T i)).length=(w.map f).sum := by
    simp only [edges,ForkPool.emit,List.length_flatMap,List.map_map,Function.comp_def,
      List.length_map,inputs,fan,Nat.add_sub_cancel_left]
    rfl
  have b : (ids.map (fun _ => 3)).sum=ids.length*3 := ForkPool.subtotal (by simp)
  rw [a]
  simp only [edges,emit,List.length_flatMap,List.map_map,Function.comp_def,List.length_map,
    nodes,tips,List.map_append,List.sum_append,List.map_cons,List.map_nil,List.sum_cons,
    List.sum_nil,source,missing,List.length_cons,List.length_nil]
  have e := addOne f w
  unfold f at e
  rw [e,b]
  simp [build,f]
  omega

theorem bill (d : ids.Nodup) (l : Below (visible ids) T) :
    let p := emit ids (tags ids T k) T i
    p.rows.length=4+ids.length+max ids.length k ∧
    (edges p).length=2+ids.length+ids.length*3+
      (ids.length*(ids.length-1)+(k-ids.length)*ids.length)+max ids.length k := by
  simp only [size,edgeCount,ForkPool.edgeCount d l,(tagsLaw d l).2.2,and_self]

#print axioms bill
#print axioms optimalPrice
#print axioms cyclicOptimal
#print axioms cyclicCase
#print axioms check
end ForkOne
end Envelope
