import LimitedSupport
namespace Envelope
namespace ForkLoss
open RankedFork AuditWalk ForkClass ForkHorizon ForkLimited KeepTrial Transcript
variable {ids w hs : Word} {es gs : Edges} {a b x y z c d i B h k m n e : Nat} {tests : List Word}

abbrev Response := Option (Nat × Nat)

def allowed (ids w : Word) := w.all (fun x => ids.contains x) && decide (2≤w.length)

def read (ids : Word) (es : Edges) (w : Word) : Response :=
  if allowed ids w then outcome es w else none

theorem legal : allowed ids w=true ↔ Over (visible ids) w ∧ 2≤w.length := by
  simp [allowed,Over,visible]

theorem diff (v : World (visible ids) B i) :
    read ids es w≠read ids (graph ids B i) w ↔
      Different (visible ids) (expose ids es) (row (visible ids) B i) w := by
  unfold read Different
  split
  · rename_i a
    obtain ⟨o,t⟩ := legal.mp a
    rw [and_iff_right o,and_iff_right t,←ForkClass.check v o t,mismatch,decide_eq_true_eq]
  rename_i a
  exact ⟨fun p => (p rfl).elim,fun p => (a (legal.mpr ⟨p.1,p.2.1⟩)).elim⟩

structure Domain (ids : Word) (B i h : Nat) : Prop where
  clean : ids.Nodup
  many : Many (visible ids)
  low : Below (visible ids) B
  invisible : i∉ids
  pos : i<B
  slots : 1≤h

theorem world (s : Domain ids B i h) : World (visible ids) B i :=
  ⟨Nat.le_of_lt s.pos,s.invisible⟩

theorem control (s : Domain ids B i h) : Small ids (graph ids B i) i h := by
  refine ⟨?_,[],s.slots,?_,?_⟩
  · intro x n p
    cases p with
    | start => rfl
    | step q l =>
      obtain ⟨_,v,f⟩ := RankedFork.edge.mp l
      cases q with
      | start => exact (s.invisible (f ▸ v)).elim
      | step _ e => exact (s.invisible ((RankedFork.edge.mp e).2.2 ▸ v)).elim
  · intro a b p _
    exact List.mem_singleton.mpr (RankedFork.edge.mp p).2.2
  intro a b p l
  exact (l (RankedFork.edge.mp p).2.1).elim

theorem member (s : Domain ids B i h) :
    InClass ids B i es ↔ Pure (visible ids) (expose ids es) (row (visible ids) B i) := by
  obtain ⟨u,b,g⟩ := location (es:=es) s.low
  rw [prepare s.low (world s) u g b]
  exact ⟨fun a => a.same,fun p => ⟨u,g,b,p⟩⟩

theorem right (s : Domain ids B i h) (p : InClass ids B i es) :
    read ids es w=read ids (graph ids B i) w := by
  apply Classical.byContradiction
  intro e
  obtain ⟨o,l,d⟩ := (diff (world s)).mp e
  exact d ((member s).mp p _ o l)

#print axioms diff
#print axioms control
#print axioms member
end ForkLoss
end Envelope
