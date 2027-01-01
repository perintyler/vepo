import RefinePolicy
namespace Envelope
namespace HistoryRefine
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryKCost

theorem isolated (q : Targets k P u) (p : Main k P v) (r : Matches u v) :
    Main k P u ∧ Profile u v := by
  have e := Nat.le_antisymm q.2.1 (p.1.2 ▸ supportLe r : k≤width u)
  have t : FullAt k P u := ⟨q,e⟩
  have h := HistoryIso.lift p.1.1.1 (e.trans p.1.2.symm) r (fun z => p.2 z u t)
  exact ⟨⟨t,fun a => p.2 (uniformOf p.1.1.1 a h q.1)⟩,h⟩

theorem peak (p : Main k P v) : Peak (Targets k P) v := by
  have m := p.1.1.1
  refine ⟨m,includeAll (by rintro _ rfl;exact p.1.1),?_⟩
  intro w t r
  obtain ⟨u,q,h⟩ := related (hasMixed r) t
  have a := isolated q p (HistoryIso.trans m h r)
  exact HistoryIso.trans (hasMixed r) ((bothWays q.1 m).mpr a.2).2 h

theorem topPeak (p : Peak (Targets k P) v) (b : k≤width v) :
    ∃ u, Main k P u ∧ Profile u v := by
  obtain ⟨u,q,r⟩ := related p.1 p.2.1
  have e := Nat.le_antisymm q.2.1 (Nat.le_trans b (supportLe r))
  obtain ⟨w,t,h⟩ := promote (P:=P) (k:=k) (w:=u) ⟨q,e⟩
  have z := HistoryIso.trans p.1 h r
  have a : Implies (Targets k P) (One w) := (peak t).2.1
  exact ⟨_,t,(bothWays t.1.1.1 p.1).mp ⟨z,p.2.2 _ a z⟩⟩

theorem mainRequired (b : Basis (Targets k P) S) (p : Main k P v) :
    ∃ u, u∈S ∧ Profile u v ∧ ∀ w∈S, Profile w v → w=u :=
  uniqueAt b (peak p)

#print axioms isolated
#print axioms peak
#print axioms topPeak
#print axioms mainRequired
end HistoryRefine
end Envelope
