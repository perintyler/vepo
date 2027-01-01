import GateCost
namespace Envelope
namespace ForkGate
open RankedFork AuditWalk Leaves ForkClass
variable {ids w u v : Word} {es : Edges} {I : Nat → Prop} {H : Row} {x y z a b c d i j k m n δ T : Nat}

open EmitGraph KeepTrial
variable {h B U : Nat} {r : Bool} {ws : List Word}

def safe (ids : Word) (ws : List Word) := ∀ w∈ws, Over (visible ids) w ∧ 2≤w.length

def packets (r : Bool) (i T : Nat) : List Word → List Packet
  | [] => []
  | w::ws => make r T i w :: packets r i (T+(cost r w.length).1) ws

def trace (es : Edges) : List Packet → List Bool
  | [] => []
  | p::ps => observe es p :: trace (es++edges p) ps

def valid (es : Edges) : List Packet → Prop
  | [] => True
  | p::ps => Unreduced es p ∧ valid (es++edges p) ps

theorem cumulative (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T)
    (l : i<T) (u : safe ids ws) :
    valid es (packets r i T ws) ∧
    trace es (packets r i T ws)=ws.map (fun w => Panel.bit es (cut i w)) := by
  induction ws generalizing es T with
  | nil => exact ⟨trivial,rfl⟩
  | cons w ws ih =>
    obtain ⟨o,t⟩ := u w List.mem_cons_self
    obtain ⟨b,a⟩ := signal (r:=r) g z o t l
    have edge := (footprint (T:=T) (r:=r) (i:=i) (w:=w)).2.2
    have inc := Nat.le_add_right T (cost r w.length).1
    have f := future g edge
    have ng := Attached.raiseBound g inc
    rw [← f] at ng
    obtain ⟨c,d⟩ := ih ng (KeepTrial.retain z inc edge) (Nat.lt_of_lt_of_le l inc)
      (fun _ m => u _ (List.mem_cons_of_mem _ m))
    rw [packets,valid,trace,List.map_cons,d,a]
    refine ⟨⟨b,c⟩,congrArg _ (List.map_congr_left ?_)⟩
    intro y m
    obtain ⟨p,_⟩ := u y (List.mem_cons_of_mem _ m)
    apply Bool.eq_iff_iff.mpr
    rw [Panel.bitLaw (r:=cut i y) p,Panel.bitLaw (r:=cut i y) p,f]

def count (ps : List Packet) :=
  ((ps.flatMap Packet.rows).length,(ps.flatMap edges).length)

def bill (r : Bool) (ws : List Word) :=
  ((ws.map fun w => (cost r w.length).1).sum,(ws.map fun w => (cost r w.length).2).sum)

theorem total :
    (packets r i T ws).length=ws.length ∧ count (packets r i T ws)=bill r ws := by
  induction ws generalizing T with
  | nil => exact ⟨rfl,rfl⟩
  | cons w ws ih =>
    obtain ⟨a,b,_⟩ := footprint (r:=r) (T:=T) (i:=i) (w:=w)
    obtain ⟨l,k⟩ := ih (T:=T+(cost r w.length).1)
    simp only [count,bill,Prod.mk.injEq] at k
    simp only [packets,List.length_cons,l,count,bill,List.flatMap_cons,List.length_append,
      List.map_cons,List.sum_cons,a,b,k.1,k.2,and_self]

#print axioms cumulative
#print axioms total
end ForkGate
end Envelope
