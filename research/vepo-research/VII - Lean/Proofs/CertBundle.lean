import CertRows
namespace Envelope
namespace HistoryCertificate
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion HistoryArtifact HistoryProbe
variable {o : Origin} {p : HistoryArtifact.Packet} {r : Probe}
variable {on detour : Bool}

abbrev Bundle := HistoryArtifact.Packet × Probe

def Good (n : Nat) (S : List Word) (p : HistoryArtifact.Packet) (r : Probe) :=
  r.pattern∈S ∧ Replay n p r ∧ r.schedule.length≤width r.pattern+7

def Extends (n : Nat) (S : List Word) (out : Option Bundle) (base : Option HistoryArtifact.Packet) :=
  out.map Prod.fst=base ∧ ∀ p r, out=some (p,r) → Good n S p r

theorem one (h : Good n S p r) : Extends n S (some (p,r)) (some p) := by
  exact ⟨rfl,by rintro _ _ t;cases t;exact h⟩

theorem absentCase (n : Nat) (S : List Word) : Extends n S Option.none Option.none :=
  ⟨rfl,by simp⟩

theorem select {α : Type} {xs : Option α} (f : α → Option Bundle) (g : α → HistoryArtifact.Packet)
    (l : ∀ x, xs=some x → Extends n S (f x) (some (g x))) :
    Extends n S (xs.bind f) (xs.map g) := by
  cases t : xs with
  | none => exact absentCase _ _
  | some a => exact l _ t

theorem paddedGood (x : w∈S) (y : Mixed w) : Good n S (plain false) (padded w) := by
  refine ⟨x,HistoryProbe.reach y,?_⟩
  simp [padded,HistorySchedule.rows,isolatedIDs,width]

theorem binaryGood (x : w∈S) (y : Mixed w) (l : 2≤n) :
    Good n S (plain true) (HistoryProbe.binary w) :=
  ⟨x,score y l,Nat.le_of_eq (HistoryProbe.count w)⟩

def basic (d : Bool) (S : List Word) : Option Bundle :=
  (S.find? HistorySolver.mixed).map fun w => (plain d,if d then HistoryProbe.binary w else padded w)

theorem basicLaw (e : detour=true → 2≤n) :
    Extends n S (basic detour S) (HistoryArtifact.basic detour S) := by
  unfold basic HistoryArtifact.basic
  cases a : S.find? HistorySolver.mixed with
  | none =>
    have h : HistoryOld.active S≠true := by
      intro z
      obtain ⟨w,u,m⟩ := HistoryOld.activeLaw.mp z
      exact List.find?_eq_none.mp a w u (mixedEq.mpr m)
    rw [ite_eq_right h]
    exact absentCase _ _
  | some w =>
    have p := List.mem_of_find?_eq_some a
    have m := mixedEq.mp (List.find?_some a)
    rw [ite_eq_left (HistoryOld.activeLaw.mpr ⟨w,p,m⟩)]
    cases detour
    · exact one (paddedGood p m)
    exact one (binaryGood p m (e rfl))

#print axioms one
#print axioms absentCase
#print axioms select
#print axioms paddedGood
#print axioms binaryGood
#print axioms basicLaw
end HistoryCertificate
end Envelope
