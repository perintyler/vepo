import OneOptimal
namespace Envelope
namespace ForkOne
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

open EmitGraph

def emit (ids w : Word) (T i : Nat) : Packet :=
  ⟨(nodes ids w T).map fun x => (x,(build ids w T).parents x),tips ids w T,i⟩

theorem printed : Prints (build ids w T) (edges (emit ids w T i)) := by
  intro x y
  simp only [edges,emit,List.mem_flatMap,List.mem_map,Prod.mk.injEq]
  constructor
  · rintro ⟨_,⟨_,t,rfl⟩,j,m,rfl,rfl⟩
    exact ⟨t,m⟩
  exact fun a => ⟨_,⟨x,a.1,rfl⟩,y,a.2,rfl,rfl⟩

theorem size : (emit ids w T i).rows.length=4+ids.length+w.length := by
  simp [emit,nodes,tips];omega

theorem high (p : x∈tips ids w T) : T+4≤x := by
  rcases List.mem_append.mp p with p|p
  · obtain ⟨_,_,rfl⟩ := List.mem_map.mp p
    unfold src;omega
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp p
  unfold skipID;omega

theorem fringe (l : Below (visible ids) T) (p : x∈tips ids w T) :
    Attached.fringe (build ids w T) x := by
  have t := high p
  have h : x∉ids := fun r => by have := l x r;omega
  refine ⟨List.mem_append_right _ p,?_⟩
  intro y u e
  rcases parts.mp u with rfl|rfl|rfl|rfl|⟨a,v,rfl⟩|⟨a,_,rfl⟩
  · simp [build] at e
  · simp [build] at e;omega
  · simp [build] at e;omega
  · simp [build,h] at e
  · rw [source] at e
    have := l a v
    simp at e;omega
  rw [missing] at e
  simp [h] at e
  omega

theorem inject {f : Nat → Nat} (d : w.Nodup) (a : ∀ x y, f x=f y → x=y) :
    (w.map f).Nodup := by
  induction w with
  | nil => simp
  | cons x w ih =>
    obtain ⟨p,q⟩ := List.nodup_cons.mp d
    refine List.nodup_cons.mpr ⟨?_,ih q⟩
    intro h
    obtain ⟨y,u,e⟩ := List.mem_map.mp h
    exact p (a y x e ▸ u)

theorem distinct (d : ids.Nodup) (u : w.Nodup) : (tips ids w T).Nodup := by
  rw [tips,List.nodup_append]
  refine ⟨inject d (by unfold src;intros;omega),inject u (by unfold skipID;intros;omega),?_⟩
  intro x p y q
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp p
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp q
  unfold src skipID
  omega

#print axioms distinct
#print axioms printed
end ForkOne
end Envelope
