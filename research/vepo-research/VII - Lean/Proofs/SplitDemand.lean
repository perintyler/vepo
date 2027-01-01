import SplitList
namespace Envelope
namespace HistorySplit
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryBinary

def target (d : Nat) := Targets 2 (One (List.range d))

theorem bounded (p : target d w) : w.length≤d := by
  obtain ⟨_,_,v,⟨_,u,k,t⟩,f,rfl⟩ := p
  obtain rfl : u=List.range d := k
  simpa using faceLe t

theorem requested (m : Mixed w) (l : w.length≤d) (s : width w≤2) :
    ∃ v, target d v ∧ Matches v w := by
  have g : w.length≤width (List.range d) := by rwa [rangeWidth]
  obtain ⟨u,a,b⟩ := HistoryAtom.select (labels g) List.nodup_range
  let f := decode w ∘ fun i => (List.range d).eraseDups.idxOf i
  have e : (u.map f).Perm w := by
    have := b.map (decode w)
    rwa [List.map_map,decodeRange] at this
  have j : Mixed u := sourceMixed e.symm.subset m
  obtain ⟨x,p,y,t,z⟩ := m
  have q : Mixed (u.map f) := ⟨x,e.symm.subset p,y,e.symm.subset t,z⟩
  have r : width (u.map f)≤2 := overCap (I:=members w)
    (HistoryInterface.capLaw.mpr s) (fun _ h => e.subset h)
  exact ⟨_,⟨q,r,u,⟨j,_,rfl,a⟩,f,rfl⟩,_,.inl rfl,q,id,by
    rw [List.map_id];exact permRatio e⟩

theorem demanded : Implies (target d) (listed (pairs d)) := by
  apply unitLaw.mpr
  apply rawLaw.mpr
  intro w t m
  obtain ⟨a,b,_,_,u,_,rfl⟩ := member.mp t
  exact requested m (by rwa [len]) (smallWidth _ _)

#print axioms bounded
#print axioms requested
#print axioms demanded
end HistorySplit
end Envelope
