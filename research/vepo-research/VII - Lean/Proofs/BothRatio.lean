import BothKey
namespace Envelope
namespace HistoryBoth
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

def AgreeOne (P : Policy) (I : Nat → Prop) (H G : Row) := ∀ w, P w → SeenOne I H G w

def Both (k : Nat) (Q P : Policy) :=
  ∀ (I : Nat → Prop) H G B, Fits k I → Bound I H B → Bound I G B →
    UnitRows I H → UnitRows I G → AgreeOne Q I H G → AgreeOne P I H G

theorem proportional (r : Ratio u v) (l : 2≤u.length) (b : 2≤v.length) :
    Picks H u i ↔ Picks H v i := by
  constructor
  · rintro ⟨_,_,q⟩
    obtain ⟨j,t,_⟩ := carry (u:=v) (v:=u) (fun x => (r x).symm) (by omega) (by omega) q
    exact ⟨b,j,t⟩
  rintro ⟨_,_,q⟩
  obtain ⟨j,t,_⟩ := carry r (by omega) (by omega) q
  exact ⟨l,j,t⟩

theorem covered (h : Bound I H B) (g : Bound I G B) (saw : AgreeOne Q I H G)
    (c : CoversAt k Q P) (t : Targets k P v) (o : Over I v) :
    Leaves.ReachEq I H G ∧ ∀ i, Picks H v i ↔ Picks G v i := by
  obtain ⟨w,p,u,d,m,f,r⟩ := c _ t
  obtain ⟨a,b,y,z⟩ := contains (Q:=Q) (v:=u) ⟨m,w,p,d⟩
  have e := (key h g y).mp (saw _ b)
  have l : 2≤(u.map f).length := by simpa using HistoryShape.two m
  have q := HistoryShape.two t.1
  have v' := e.2 _ z m f (fun _ j => o _ (HistoryCover.support r (positive t.1) j))
  exact ⟨e.1,fun i => (proportional r l q).symm.trans ((v' i).trans (proportional r l q))⟩

#print axioms proportional
#print axioms covered
end HistoryBoth
end Envelope
