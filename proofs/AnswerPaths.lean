import AnswerIDs
namespace Envelope
namespace HistoryAnswer
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion HistoryArtifact HistoryProbe HistoryCertificate AuditWalk
variable {es gs : Edges} {s t : Outcome}
variable {o : Origin} {p : HistoryArtifact.Packet} {r : Probe}
variable {on detour : Bool}

theorem walk : Route (graph es) x y n ↔ Walk es x y n := by
  constructor
  · intro h
    induction h with
    | self => exact .start
    | step e _ ih => exact EmitGraph.prepend e ih
  intro h
  induction h with
  | start => exact .self _
  | step _ e ih => exact Rewire.append ih (.step e (.self _))

theorem exposeEq (w : Word) (es : Edges) :
    row (members w) (graph es) = expose w es := by
  funext i j k
  exact propext (and_congr Iff.rfl walk)

def extra (r : Probe) := r.schedule.flatMap fun t => t.2.map (t.1,·)

def Prints (E : Extension) (r : Probe) :=
  ∀ i v, (i,v)∈r.schedule ↔ E.fresh i ∧ E.parents i=v

theorem printed (t : Prints E r) : EmitGraph.Prints E (extra r) := by
  intro i j
  simp only [extra,List.mem_flatMap,List.mem_map,Prod.mk.injEq]
  constructor
  · rintro ⟨⟨x,v⟩,a,y,b,rfl,rfl⟩
    obtain ⟨u,e⟩ := (t _ _).mp a
    exact ⟨u,by rwa [e]⟩
  rintro ⟨a,b⟩
  exact ⟨(i,E.parents i),(t _ _).mpr ⟨a,rfl⟩,j,b,rfl,rfl⟩

def Late (B : Nat) (r : Probe) := ∀ i v, (i,v)∈r.schedule → B≤i

theorem realize (t : Prints E r) (a : Legal (members v) E)
    (b : Separate (members v) (expose v es) E)
    (d : Box (members v) (graph es) B) (l : Late B r) :
    EmitGraph.Matches v es E (extra r) := by
  apply (EmitGraph.separated (printed t) a b).mpr
  intro x u y e
  exact (Nat.not_le_of_lt (d.2 _ _ e).1 (l _ _ ((t _ _).mpr ⟨u,rfl⟩))).elim

#print axioms walk
#print axioms exposeEq
#print axioms printed
#print axioms realize
end HistoryAnswer
end Envelope
