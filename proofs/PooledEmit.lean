import PooledPrice
namespace Envelope
namespace ForkPool
open RankedFork AuditWalk Leaves ForkClass KeepTrial
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

open ForkLoss ForkHorizon ForkLimited

open EmitGraph

def emit (ids w : Word) (T i : Nat) : Packet :=
  let xs := inputs T w
  ⟨xs.map fun x => (x,(fan ids w T).parents x),xs,i⟩

theorem printed : Prints (fan ids w T) (edges (emit ids w T i)) := by
  intro x y
  simp only [edges,emit,List.mem_flatMap,List.mem_map,Prod.mk.injEq]
  constructor
  · rintro ⟨_,⟨_,t,rfl⟩,j,m,rfl,rfl⟩
    exact ⟨t,m⟩
  exact fun a => ⟨_,⟨x,a.1,rfl⟩,y,a.2,rfl,rfl⟩

theorem fringe (b : Below (visible ids) T) (f : x∈inputs T w) :
    Attached.fringe (fan ids w T) x := by
  refine ⟨f,?_⟩
  intro y _ p
  have l := b x (List.mem_filter.mp p).1
  exact Nat.not_le_of_gt l (late _ (show (fan ids w T).fresh x from f))

theorem distinct (u : w.Nodup) : (inputs T w).Nodup := by
  induction w with
  | nil => simp [inputs]
  | cons x w ih =>
    obtain ⟨n,d⟩ := List.nodup_cons.mp u
    simp only [inputs,List.map_cons,List.nodup_cons]
    refine ⟨?_,ih d⟩
    rintro p
    obtain ⟨_,m,e⟩ := List.mem_map.mp p
    exact n (Nat.add_left_cancel e ▸ m)

theorem fixed (g : Bound (visible ids) H T) (u : w.Nodup) :
    maxima (Path (fan ids w T) H) (inputs T w)=inputs T w := by
  classical
  unfold maxima
  rw [noDup (distinct u)]
  apply List.filter_eq_self.mpr
  intro y m
  apply decide_eq_true
  rintro x _ ne ⟨_,p⟩
  exact ne (Attached.stranded g late (fringe g.visible m) p)

theorem observeFan (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T)
    (u : w.Nodup) :
    Unreduced es (emit ids w T i) ∧
    (observe es (emit ids w T i)=true ↔
    Picks (Path (fan ids w T) (expose ids es)) (inputs T w) i) := by
  have a : Matches ids es (fan ids w T) (edges (emit ids w T i)) :=
    (separated printed legal (sep g late)).mpr
      (fun x f y m => False.elim ((Nat.not_le_of_gt (z x y m)) (late _ f)))
  have t : Over (Vis (visible ids) (fan ids w T)) (inputs T w) := fun _ m => .inr m
  have e : Unreduced es (emit ids w T i) := (sameMaxima a t).trans (fixed g u)
  exact ⟨e,(truth e).trans (and_congr_right fun _ => exists_congr fun _ => exactScore a t _ _)⟩

#print axioms printed
#print axioms observeFan
end ForkPool
end Envelope
