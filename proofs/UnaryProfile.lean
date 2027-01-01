import UnaryPrune
namespace Envelope
namespace HistoryUnarySolve
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f : Nat → Nat} {A C D : Word}

theorem transport (m : Mixed v) (a' : Mixed w) (p : Profile v w) (h : HistoryMutual.Supplies d u v) :
    HistoryMutual.Supplies d u w := by
  obtain ⟨f,n,r⟩ := p
  have a := pushSupply h f (Nat.le_of_eq (widthOf n).symm)
  have l : 0<(v.map f).length := by simpa using positive m
  have z := HistoryCover.support r (positive a')
  have b : width (v.map f)≤width w :=
    overCap (HistoryInterface.capLaw.mpr (Nat.le_refl _)) (fun _ t => z t)
  refine ⟨Nat.le_trans a.1 (Nat.add_le_add_left b _),?_⟩
  rcases a.2 with ⟨i,F,t⟩|⟨x,i,j,t⟩
  · exact .inl ⟨i,F,HistoryIso.chain l t r⟩
  exact .inr ⟨x,i,j,HistoryIso.chain l t r⟩

theorem strongest (m : Mixed v) (a : Mixed w) :
    (∀ d u, HistoryMutual.Supplies d u v → HistoryMutual.Supplies d u w) ↔ Profile v w := by
  constructor
  · intro t
    have h := t 0 v ⟨by simp,.inl ⟨positive m,id,by rw [List.map_id];intro;rfl⟩⟩
    rcases h with ⟨l,⟨_,f,q⟩|⟨_,i,j,_⟩⟩
    · have b := supportLe (u:=v) (w:=w) ⟨_,.inl rfl,m,f,q⟩
      exact ⟨f,HistoryIso.injective (by omega) (onto m q),q⟩
    omega
  exact fun t _ _ => transport m a t

#print axioms transport
#print axioms strongest
end HistoryUnarySolve
end Envelope
