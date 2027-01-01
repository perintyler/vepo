import ForkInspect
namespace Envelope
namespace ForkClass
open RankedFork AuditWalk KeepTrial
variable {ids w : Word} {es : Edges} {I : Nat → Prop} {H G : Row} {a b x y c d i B k m n : Nat}

def recognize (ids : Word) (es : Edges) (B i : Nat) :=
  let f := WalkLayers.book es ids
  if i<B then direct ids es i && separate ids f else noMeet ids f

theorem memberLaw (h : Below (visible ids) B) (m : Many (visible ids))
    (v : World (visible ids) B i) :
    recognize ids es B i=true ↔ InClass ids B i es := by
  obtain ⟨u,_,a⟩ := location (es:=es) h
  have b : Bound (visible ids) (expose ids (graph ids B i)) (startAt es B) := by
    rw [model v]
    exact Attached.raiseBound (RankedFork.bounded h) u
  rw [InClass,full a b unit unit,model v]
  dsimp only [recognize]
  split
  · rename_i s
    rw [Bool.and_eq_true,directLaw,separateLaw WalkLayers.audited,common unit m v.2 s]
  rename_i s
  have : i=B := Nat.le_antisymm v.1 (Nat.le_of_not_lt s)
  subst i
  rw [noMeetLaw WalkLayers.audited,independent unit]

theorem agreement (h : Below (visible ids) B) (m : Many (visible ids))
    (v : World (visible ids) B i) :
    recognize ids es B i=true ↔ WalkLayers.compare es (graph ids B i) ids=none := by
  rw [memberLaw h m v,WalkLayers.equivalent]
  rfl

def classify (ids : Word) (es : Edges) (B : Nat) (xs : Word) :=
  if ForkPlan.ready ids B xs then xs.filter (recognize ids es B) else []

theorem classLaw {xs : Word} :
    i∈classify ids es B xs ↔ ForkPlan.Domain ids B xs ∧ i∈xs ∧ InClass ids B i es := by
  unfold classify
  split
  · rename_i h
    have d := ForkPlan.readyLaw.mp h
    rw [List.mem_filter,and_iff_right d]
    exact and_congr_right fun a => memberLaw d.1 d.2.1 (d.2.2.1 _ a)
  rename_i h
  simp [←ForkPlan.readyLaw,h]

#print axioms agreement
#print axioms classLaw
end ForkClass
end Envelope
