import BridgeSpine
namespace Envelope
namespace HistoryBridge
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on : Bool}

open CoverDAG in
theorem removed (p : Mark w a b) :
    ¬HistoryBridge.graph w a b false (source w b) (center w) := by
  intro t
  have l := (HistoryBridge.bound p false).visible b p.2.1
  have s : center w<CoverDAG.cap w := by unfold CoverDAG.cap;omega
  unfold HistoryBridge.graph source at t
  generalize hx : slot (CoverDAG.cap w) b w.length = x at t
  generalize hy : center w=y at t
  cases t with
  | @next i j u r =>
    have e := (slotLaw ((HistoryBridge.bound p false).visible i u) (j+1)).2
    rw [← hy,Nat.div_eq_of_lt s] at e
    omega
  | @exit i j y r =>
    have e := congrArg (· % CoverDAG.cap w) hx
    rw [(slotLaw l _).1,(slotLaw ((HistoryBridge.bound p false).visible i
      ((HistoryBridge.bound p false).row _ _ _ r).1) _).1] at e
    exact r.2.elim (by simp) (fun z => z.elim (fun f => f e.symm) (fun f => f hy.symm))

theorem edge (p : Mark w a b) :
    CoverDAG.Deletes (members w) (graph w a b true) (graph w a b false)
      (CoverDAG.source w b) (center w) := by
  have t := CoverDAG.edge p.2.1
  refine ⟨t.1,t.2.1,removed p,?_⟩
  intro i j
  constructor
  · intro e
    cases e with
    | next u h => exact .inl (.next u h)
    | @exit x d y r =>
      by_cases z : x=b ∧ j=center w
      · obtain ⟨rfl,rfl⟩ := z
        have h : menu w true x (center w) (d+1) :=
          r.1.resolve_right fun u => Nat.ne_of_gt (middle p.2.1) u.2.1
        have f := ((centerRow p.2.1).mp h).2
        unfold base at f
        exact .inr ⟨by rw [CoverDAG.source,show d=w.length by omega],rfl⟩
      exact .inl (.exit ⟨r.1,.inr (by omega)⟩)
  rintro (e|⟨rfl,rfl⟩)
  · cases e with
    | next u h => exact .next u h
    | exit r => exact .exit ⟨r.1,.inl rfl⟩
  exact .exit ⟨.inl ((centerRow p.2.1).mpr ⟨rfl,rfl⟩),.inl rfl⟩

#print axioms removed
#print axioms edge
end HistoryBridge
end Envelope
