import KCostTop
namespace Envelope
namespace HistoryKCost
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso

def Goal (k d : Nat) := Targets k (One (List.range d))

theorem member (p : Goal k d w) : Pool k d w := by
  refine ⟨p.1,p.2.1,?_⟩
  obtain ⟨v,⟨_,u,r,t⟩,f,rfl⟩ := p.2.2
  obtain rfl : u=List.range d := r
  simpa using faceLe t

theorem covered (p : Pool k d w) : ∃ v, Goal k d v ∧ Matches v w := by
  have g : w.length≤width (List.range d) := by rw [rangeWidth];exact p.2.2
  obtain ⟨u,a,b⟩ := HistoryAtom.select (labels g) List.nodup_range
  let f := decode w ∘ fun i => (List.range d).eraseDups.idxOf i
  have e : (u.map f).Perm w := by
    have := b.map (decode w)
    rwa [List.map_map,decodeRange] at this
  have j := sourceMixed e.symm.subset p.1
  obtain ⟨x,r,y,t,z⟩ := p.1
  have q : Mixed (u.map f) := ⟨x,e.symm.subset r,y,e.symm.subset t,z⟩
  have h : width (u.map f)≤k := overCap (I:=members w)
    (HistoryInterface.capLaw.mpr p.2.1) (fun _ l => e.subset l)
  exact ⟨_,⟨q,h,u,⟨j,_,rfl,a⟩,f,rfl⟩,_,.inl rfl,q,id,by
    rw [List.map_id];exact permRatio e⟩

theorem same (k d : Nat) : Equivalent (Goal k d) (Pool k d) :=
  ⟨unitLaw.mpr (rawLaw.mpr fun _ p _ => covered p),includeAll fun _ => member⟩

theorem solvePool : Within k Q (One (List.range d)) ↔ Implies Q (Pool k d) := by
  rw [exactLaw,← capTarget]
  exact ⟨fun t => compose t (same k d).1,fun t => compose t (same k d).2⟩

theorem existsList (k d : Nat) : ∃ S, Part S (Pool k d) ∧ Basis (Pool k d) S :=
  finiteGen.mpr ⟨d,fun _ p m => own (positive m) p.2.2⟩

#print axioms covered
#print axioms same
#print axioms solvePool
#print axioms existsList
end HistoryKCost
end Envelope
