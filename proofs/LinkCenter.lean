import LinkCore
namespace Envelope
namespace HistoryDirect
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero

variable {on : Bool} {f F : Nat → Nat}

theorem centerSum (p : Mark w a b) (s : Sum (link w a b on) v (center w) n) :
    Sum (menu w on) v (center w) n := by
  have := middle p.2.1
  induction v generalizing n with
  | nil => exact s
  | cons x v ih =>
    obtain ⟨u,t,r,q,rfl⟩ := s
    exact ⟨_,_,r.resolve_right (fun d => by have := d.2.1;omega),ih q,rfl⟩

theorem hit (p : Mark w a b) :
    Best (link w a b true) w (center w) (w.length*base w) := by
  have t := HistoryCover.hit (w:=w) ⟨a,p.1,b,p.2.1,p.2.2⟩
  refine ⟨add t.1,fun i n s => ?_⟩
  by_cases l : n<toll w
  · exact t.2 i n (low s l)
  exact .inl (by unfold toll at l;omega)

theorem change (p : Mark w a b) :
    Picks (link w a b true) w (center w) ∧ ¬Picks (link w a b false) w (center w) := by
  refine ⟨⟨HistoryShape.two ⟨a,p.1,b,p.2.1,p.2.2⟩,_,hit p⟩,?_⟩
  rintro ⟨_,_,h⟩
  obtain ⟨_,q⟩ := Copies.common (centerSum p h.1) _ p.1
  exact Bool.false_ne_true ((centerRow p.1).mp q).1

theorem forced (p : Mark w a b) (s : v⊆w) (h : Best (link w a b true) v (center w) n) :
    Ratio v w :=
  HistoryCover.forced s ⟨centerSum p h.1,fun _ _ t => h.2 _ _ (add t)⟩

#print axioms centerSum
#print axioms hit
#print axioms change
#print axioms forced
end HistoryDirect
end Envelope
