import CycleBud
namespace Envelope
namespace HistoryAcyclic
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth
variable {on detour : Bool}

def name2 (a b i : Nat) := if i=0 then a else b

theorem named2 (z : a≠b) : Named [0,0,1] (name2 a b) := by
  simp [Named,name2,z,Ne.symm z]

theorem dedup2 (z : a≠b) : ([a,a,b] : Word).eraseDups=[a,b] := by
  simpa [name2,show ([0,0,1] : Word).eraseDups=[0,1] by decide]
    using HistoryShape.ordered (named2 z)

theorem budMax (h : Bound I H B) (p : I x) (q : I y) (r : ¬Reach H x y) :
    maxima (Path (bud B x) H) [B,B,y]=[B,y] := by
  classical
  have a := h.visible _ q
  have e : ¬Reach (Path (bud B x) H) B y := by
    rintro ⟨_,z⟩
    rcases (budPath p h).mp z with ⟨_,_⟩|⟨_,t,_⟩
    · omega
    exact r ⟨_,t⟩
  have f : ¬Reach (Path (bud B x) H) y B := by
    rintro ⟨_,z⟩
    exact Nat.lt_irrefl _ (h.row _ _ _ ((fromOld (budSep h) q).mp z)).2
  rw [maxima,dedup2 (by omega),List.filter_eq_self]
  simp [e,f]

theorem liftOne (h : Bound I H B) (g : Bound I G B) (p : I x) (q : I y)
    (r : ¬Reach H x y) (s : ¬Reach G x y) (l : 1≤d)
    (t : Limited d 1 I H G [0,0,1]) :
    Picks H [x,y] c ↔ Picks G [x,y] c := by
  have a := h.visible _ q
  have z := t (bud B x) (budLegal p) (budSep h) (budSep g)
    (by simp [Prune.Narrow,bud]) (budFit l) _ (named2 (a:=B) (b:=y) (by omega))
    (by simp [Over,name2,Leaves.Vis,bud,q])
  have e := z.2.2 c
  change Picks _ (maxima _ [B,B,y]) _ ↔ Picks _ (maxima _ [B,B,y]) _ at e
  rw [budMax h p q r,budMax g p q s] at e
  exact (offset (u:=[B,y]) (v:=[x,y]) rfl (fun _ _ => budSum p q h)).symm.trans
    (e.trans (offset (u:=[B,y]) (v:=[x,y]) rfl (fun _ _ => budSum p q g)))

#print axioms named2
#print axioms dedup2
#print axioms budMax
#print axioms liftOne
end HistoryAcyclic
end Envelope
