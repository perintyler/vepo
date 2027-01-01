import DualClean
namespace Envelope
namespace ForkDual
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

open EmitGraph

def emit (ids w : Word) (T i : Nat) : Packet :=
  ⟨(nodes ids w T).map fun x => (x,(build ids w T).parents x),raw ids w T,i⟩

theorem printed : Prints (build ids w T) (edges (emit ids w T i)) := by
  intro x y
  simp only [edges,emit,List.mem_flatMap,List.mem_map,Prod.mk.injEq]
  constructor
  · rintro ⟨_,⟨_,t,rfl⟩,j,m,rfl,rfl⟩
    exact ⟨t,m⟩
  exact fun a => ⟨_,⟨x,a.1,rfl⟩,y,a.2,rfl,rfl⟩

theorem size :
    (emit ids w T i).rows.length=1+2*ids.length+w.length ∧
    (emit ids w T i).inputs.length=ids.length+w.length := by
  simp [emit,nodes,raw,upper];omega

theorem cost :
    (edges (emit ids w T i)).length=
      3*ids.length+(edges (ForkPool.emit ids w T i)).length := by
  let f := fun x => (ids.filter fun y => y≠x).length
  have a : (edges (ForkPool.emit ids w T i)).length=(w.map f).sum := by
    simp only [edges,ForkPool.emit,List.length_flatMap,List.map_map,Function.comp_def,
      List.length_map,inputs,fan,Nat.add_sub_cancel_left]
    rfl
  have b : (ids.map (fun _ => 2)).sum=ids.length*2 := ForkPool.subtotal (by simp)
  have c : (ids.map (fun _ => 1)).sum=ids.length*1 := ForkPool.subtotal (by simp)
  rw [a]
  have q : (build ids w T).parents T=[] := by simp [build]
  simp only [edges,emit,List.length_flatMap,List.map_map,Function.comp_def,List.length_map,
    nodes,raw,upper,List.map_append,List.sum_append,List.map_cons,List.sum_cons,
    armRow,midRow,topRow,q,List.length_cons,List.length_nil]
  rw [b,c]
  unfold f
  omega

theorem bill (d : ids.Nodup) (l : Below (visible ids) T) :
    let p := emit ids (tags ids T k) T i
    p.rows.length=1+2*ids.length+max ids.length k ∧ p.inputs.length=ids.length+max ids.length k ∧
    (edges p).length=3*ids.length+(ids.length*(ids.length-1)+(k-ids.length)*ids.length) := by
  simp only [size.1,size.2,cost,ForkPool.edgeCount d l,(tagsLaw d l).2.2,and_self]

#print axioms bill
end ForkDual
end Envelope
