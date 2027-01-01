import GateRun
namespace Envelope
namespace ForkGate
open RankedFork AuditWalk Leaves ForkClass
variable {ids w u v : Word} {es : Edges} {I : Nat → Prop} {H : Row} {x y z a b c d i j k m n δ T : Nat}

open EmitGraph KeepTrial
variable {h B U : Nat} {r : Bool} {ws : List Word}

open ForkLoss

theorem scheduled (s : Domain ids B i h) (e : w∈queries ids i h) :
    Over (visible ids) w ∧ 2≤w.length ∧ w.length≤h+1 ∧ Mixed w := by
  have t := Nat.succ_le_succ s.slots
  obtain ⟨o,a,b⟩ := (ForkLimited.sufficient (h:=h) s.clean s.many t s.invisible s.pos).1 w e
  refine ⟨o,a,b,?_⟩
  obtain ⟨x,_,y,_,d,rfl⟩ := ForkLimited.shaped s.clean t e
  exact both (ForkLimited.spans t).1 d

def probeAll (r : Bool) (ids : Word) (T i h : Nat) (es : Edges) :=
  (trace es (packets r i T (queries ids i h))).all id

theorem classify (s : Domain ids B i h) (a : ForkLimited.Fits ids es i h)
    (g : Bound (visible ids) (expose ids es) T) (z : Isolated es T) (l : i<T) :
    valid es (packets r i T (queries ids i h)) ∧
    (probeAll r ids T i h es=true ↔ InClass ids B i es) := by
  have u : safe ids (queries ids i h) := fun _ e =>
    ⟨(scheduled s e).1,(scheduled s e).2.1⟩
  obtain ⟨v,q⟩ := cumulative (r:=r) g z l u
  refine ⟨v,?_⟩
  rw [probeAll,q,certify s a]
  simp only [List.all_eq_true,List.mem_map,forall_exists_index,and_imp,forall_apply_eq_imp_iff₂,id]
  apply forall_congr'
  intro w
  apply forall_congr'
  intro e
  obtain ⟨o,t,_,p⟩ := scheduled s e
  exact reference o p t s.invisible s.pos

theorem membership (s : Domain ids B i h) (a : ForkLimited.Fits ids es i h) :
    let ps := packets r i (startAt es B) (queries ids i h)
    valid es ps ∧ ps.length=ForkLoss.size ids i h ∧
    count ps=bill r (queries ids i h) ∧
    (probeAll r ids (startAt es B) i h es=true ↔ InClass ids B i es) := by
  obtain ⟨u,z,g⟩ := location (es:=es) s.low
  obtain ⟨v,c⟩ := classify (r:=r) s a g z (Nat.lt_of_lt_of_le s.pos u)
  exact ⟨v,total.1.trans (ForkLoss.length s),total.2,c⟩

#print axioms scheduled
#print axioms classify
#print axioms membership
end ForkGate
end Envelope
