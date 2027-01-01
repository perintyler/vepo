import AliasPaths
namespace Envelope
namespace HistoryAliases
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual
variable {F f : Nat → Nat}

def EqualPicks (H G : Row) (w : Word) := ∀ c, Picks H w c ↔ Picks G w c

theorem move (r : Ratio u w) (p : 0<u.length) (m : Mixed w)
    (e : EqualPicks H G u) : EqualPicks H G w := by
  have b := HistoryCover.support (u:=w) (v:=u) (fun x => (r x).symm) p
  have a := HistoryShape.two m
  obtain ⟨x,i,y,j,z⟩ := m
  have l := HistoryShape.two (w:=u) ⟨x,b i,y,b j,z⟩
  exact fun _ => (HistoryBoth.proportional r l a).symm.trans
    ((e _).trans (HistoryBoth.proportional r l a))

theorem raw (h : Bound I H B) (g : Bound I G B) (o : Over I w) (m : Mixed w)
    (t : Limited d 1 I H G u) (l : width u≤d+width w) (a : HistoryMutual.Raw u w) :
    EqualPicks H G w := by
  obtain ⟨p,F,r⟩ := a
  have q : 0<(u.map F).length := by simpa using p
  have b := HistoryCover.support (u:=w) (v:=u.map F) (fun x => (r x).symm) q
  have e : Over I (u.map F) := fun _ j => o _ (HistoryCover.support r (positive m) j)
  obtain ⟨v,s,y,j,z⟩ := roots b l
  have a := t (buds v B F) (HistoryAliases.legal s e) (HistoryAliases.sep h) (HistoryAliases.sep g)
    (fun _ _ => Nat.le_refl _) (room y) _ (named h e j) (visible e)
  apply move r q m
  obtain ⟨x,k,_⟩ := m
  obtain ⟨i,f,n,_⟩ := z _ k
  have len : (u.map (rename v B F)).length=(u.map F).length := by simp
  intro c
  exact (HistoryAcyclic.offset len (fun _ _ => score h e f n)).symm.trans
    ((a.2.1 c).trans (HistoryAcyclic.offset len (fun _ _ => score g e f n)))

#print axioms move
#print axioms raw
end HistoryAliases
end Envelope
