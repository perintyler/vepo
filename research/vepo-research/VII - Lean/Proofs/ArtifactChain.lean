import ArtifactCore
namespace Envelope
namespace HistoryArtifact
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion
variable {on detour : Bool}

def plain (d : Bool) : Packet :=
  ⟨[0,1],HistoryDeletion.emit d true,HistoryDeletion.emit d false,5,2,3⟩

theorem pair : members [0,1]=Visible := by
  funext i
  apply propext
  simp [members,Visible]
  omega

theorem plainLaw (d : Bool) :
    Valid m n Q P (plain d) ↔ ¬Transfer m n Q P Visible (HistoryDeletion.chain d true) (HistoryDeletion.chain d false) := by
  have eq : ∀ b, graph (HistoryDeletion.emit d b)=HistoryDeletion.chain d b := by
    intro b
    funext i j
    exact propext HistoryDeletion.emitLaw
  dsimp only [Valid,plain]
  rw [pair,eq,eq]
  exact ⟨fun h => h.2.2.2.2.2.2,
    fun h => ⟨by decide,box ..,box ..,dag d true,dag d false,deletion d,h⟩⟩

theorem inactive (h : ¬HistoryZero.Active Q) (r : HistoryZero.Active P) :
    Valid m n Q P (plain false) := by
  rw [plainLaw]
  obtain ⟨w,p,t⟩ := r
  intro z
  apply isolated (n:=n) t
  refine z ?_ w p
  intro v q E a b c _
  exact (HistoryShape.alone (cut (box false true)) (cut (box false false))
    (fun g => h ⟨v,q,g⟩)).mpr (HistoryCover.units (Rewire.units ..) (Rewire.units ..)) E a b c

theorem unequal (a : m≤1) (b : 2≤n) (r : HistoryZero.Active P) :
    Valid m n Q P (plain true) := by
  rw [plainLaw]
  obtain ⟨w,p,t⟩ := r
  exact fun z => HistoryDeletion.binary t b (z (fun v _ => HistoryJoin.raise a (unary v)) w p)

#print axioms pair
#print axioms plainLaw
#print axioms inactive
#print axioms unequal
end HistoryArtifact
end Envelope
