import LadderExact
namespace Envelope
namespace ForkLadder
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open Label
variable {r : Label}

open EmitGraph

def nodes (ids w : Word) (T : Nat) := (labels ids w).map (code T)


def emit (ids w : Word) (T i : Nat) : Packet :=
  ⟨(nodes ids w T).map fun x => (x,(make ids w T).parents x),raw ids w T,i⟩

theorem printed : Prints (make ids w T) (edges (emit ids w T i)) := by
  intro x y
  simp only [edges,emit,List.mem_flatMap,List.mem_map,Prod.mk.injEq]
  constructor
  · rintro ⟨_,⟨_,t,rfl⟩,j,m,rfl,rfl⟩
    exact ⟨t,m⟩
  exact fun a => ⟨_,⟨x,a.1,rfl⟩,y,a.2,rfl,rfl⟩

theorem size :
    (emit ids w T i).rows.length=2+2*ids.length+3*w.length ∧
    (emit ids w T i).inputs.length=ids.length+w.length := by
  simp [emit,nodes,labels,raw,middle,upper];omega


theorem distinctRows (d : ids.Nodup) (u : w.Nodup) : (nodes ids w T).Nodup := by
  have t : (List.range (w.length+1)).Nodup := List.nodup_range
  unfold nodes labels
  simp only [List.map_cons,List.map_append,List.map_map,List.nodup_cons,List.nodup_append]
  refine ⟨?_,⟨⟨⟨⟨ForkOne.inject d (by simp),
    ForkOne.inject d (by simp),?_⟩,
    ForkOne.inject t (by simp),?_⟩,
    ForkOne.inject u (by simp),?_⟩,
    ForkOne.inject u (by simp),?_⟩⟩
  all_goals simp [Function.comp_def] <;> grind [ForkLadder.inj]

#print axioms printed
#print axioms size
#print axioms distinctRows
end ForkLadder
end Envelope
