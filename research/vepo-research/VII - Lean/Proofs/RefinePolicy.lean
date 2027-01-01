import RefineFace
namespace Envelope
namespace HistoryRefine
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryKCost

def Main (k : Nat) (P : Policy) (v : Word) :=
  FullAt k P v ∧ (Uniform v → ∀ w, FullAt k P w → Uniform w)

def Residual (k : Nat) (P : Policy) (v : Word) :=
  P v ∧ Mixed v ∧ width v<k

def Reduced (k : Nat) (P : Policy) (v : Word) := Main k P v ∨ Residual k P v

theorem promote (p : FullAt k P w) : ∃ v, Main k P v ∧ Matches v w := by
  by_cases t : Uniform w ∧ ∃ v, FullAt k P v ∧ ¬Uniform v
  · obtain ⟨u,v,a,b⟩ := t
    exact ⟨_,⟨a,fun h => (b h).elim⟩,
      (either a.1.1 p.1.1 (a.2.trans p.2.symm)).mpr (.inr u)⟩
  exact ⟨w,⟨p,fun u v a => Classical.byContradiction (fun b => t ⟨u,v,a,b⟩)⟩,reflexive p.1.1⟩

theorem included (p : Reduced k P w) : Targets k P w := by
  rcases p with r|⟨q,m,s⟩
  · exact r.1.1
  exact ⟨m,Nat.le_of_lt s,w,⟨m,_,q,.inl rfl⟩,id,List.map_id _⟩

theorem supply (p : Targets k P v) : ∃ w, Reduced k P w ∧ Matches w v := by
  obtain ⟨m,b,u,⟨a,w,t,r⟩,f,rfl⟩ := p
  by_cases d : k≤width w
  · obtain ⟨j,c,g⟩ := fromFace t d r m b
    obtain ⟨i,e,h⟩ := promote c
    exact ⟨i,.inl e,HistoryIso.trans m h g⟩
  have z : Matches w (u.map f) := ⟨u,r,a,f,fun _ => rfl⟩
  exact ⟨w,.inr ⟨t,hasMixed z,by omega⟩,z⟩

theorem reduceLaw : Equivalent (Reduced k P) (Targets k P) :=
  ⟨unitLaw.mpr (rawLaw.mpr fun _ p _ => supply p),includeAll fun _ => included⟩

theorem testLaw : Within k Q P ↔ Implies Q (Reduced k P) := by
  rw [exactLaw,← capTarget]
  exact ⟨fun r => compose r reduceLaw.2,fun r => compose r reduceLaw.1⟩

#print axioms promote
#print axioms included
#print axioms supply
#print axioms reduceLaw
#print axioms testLaw
end HistoryRefine
end Envelope
