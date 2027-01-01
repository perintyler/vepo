import AnswerPair
namespace Envelope
namespace HistoryAnswer
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion HistoryArtifact HistoryProbe HistoryCertificate AuditWalk
variable {es gs : Edges} {s t : Outcome}
variable {o : Origin} {p : HistoryArtifact.Packet} {r : Probe}
variable {on detour : Bool}

def hidden : Edges := [(1,2)]
def collision : Probe := ⟨[1,2],[(1,[]),(2,[])],[1,2]⟩
def isolated : Extension where
  fresh i := i=1 ∨ i=2
  parents _ := []

theorem stop {es : Edges} (z : ∀ i, (0,i)∉es) (h : Walk es 0 x n) : x=0 ∧ n=0 := by
  induction h with
  | start => exact ⟨rfl,rfl⟩
  | step _ e ih =>
    obtain ⟨rfl,rfl⟩ := ih
    exact (z _ e).elim

theorem unreachable {es : Edges} (z : ∀ i, (0,i)∉es) :
    expose [0] es=expose [0] [] := by
  funext i j k
  apply propext
  constructor
  · rintro ⟨p,t⟩
    obtain rfl := List.mem_singleton.mp p
    obtain ⟨rfl,rfl⟩ := stop z t
    exact ⟨by simp,.start⟩
  rintro ⟨p,t⟩
  obtain rfl := List.mem_singleton.mp p
  obtain ⟨rfl,rfl⟩ := stop (by simp) t
  exact ⟨by simp,.start⟩

theorem collisionLaw :
    Legal (AuditWalk.visible [0]) isolated ∧ Separate (AuditWalk.visible [0]) (expose [0] hidden) isolated ∧
    Ready [0] collision.schedule ∧ Prints isolated collision ∧
    expose [0] hidden=expose [0] [] ∧
    ids (play hidden collision)≠ids (play [] collision) := by
  refine ⟨⟨⟨3,?_⟩,id,by simp [isolated]⟩,⟨?_,?_⟩,by simp [Ready,collision],
    ?_,unreachable (by simp [hidden]),by decide +kernel⟩
  · simp [isolated]
  · simp [AuditWalk.visible,isolated]
  · rintro i c n ⟨p,q⟩
    obtain rfl := List.mem_singleton.mp p
    obtain ⟨rfl,rfl⟩ := stop (by simp [hidden]) q
    simp [isolated,AuditWalk.visible]
  simp [Prints,isolated,collision]
  grind

#print axioms stop
#print axioms unreachable
#print axioms collisionLaw
end HistoryAnswer
end Envelope
