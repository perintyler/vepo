import LinkZero
namespace Envelope
namespace HistoryDirect
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero

def Images (k : Nat) (Q P : Policy) := ∀ v, Targets k P v → Supplied Q v

theorem projected (t : Tests k 0 1 Q P) : Images k Q P := by
  intro v l
  obtain ⟨a,x,b,y,e⟩ := l.1
  have p : Mark v a b := ⟨x,y,e⟩
  apply Classical.byContradiction
  intro z
  obtain ⟨u,⟨m,w,q,d⟩,f,rfl⟩ := l.2.2
  have r := t _ _ _ _ (HistoryInterface.capLaw.mpr l.2.1) (bound p true) (bound p false)
    (unit ..) (unit ..) (rows p z) _ q
  have u := HistoryBoth.extract (bound p true) (bound p false) r d m f (fun _ b => b)
  exact (change p).2 ((u _).mp (change p).1)

theorem needs (d : Images k Q P) : HistoryZero.Needed k Q P := by
  rintro l ⟨w,t,m⟩
  obtain ⟨x,a,y,b,z⟩ := m
  let f : Nat → Nat := fun i => if i=x then 0 else 1
  have q : Mixed (w.map f) :=
    ⟨0,List.mem_map.mpr ⟨x,a,by simp [f]⟩,1,List.mem_map.mpr ⟨y,b,by simp [f,Ne.symm z]⟩,
      by decide⟩
  have p : width (w.map f)≤k := by
    apply overCap (fit l)
    intro i u
    obtain ⟨j,_,rfl⟩ := List.mem_map.mp u
    unfold f Visible
    split <;> decide
  obtain ⟨u,h,r⟩ := d _ ⟨q,p,w,⟨⟨x,a,y,b,z⟩,w,t,.inl rfl⟩,f,rfl⟩
  exact ⟨u,h,r.1⟩

theorem one : Tests k 0 1 Q P ↔ Images k Q P := by
  refine ⟨projected,fun t => ?_⟩
  by_cases l : k<2
  · exact trivialCap l
  intro I H G B a h g r s q w p
  by_cases z : Mixed w
  · have e := HistoryZero.observed (needs t) (by omega) h g q p z
    apply HistoryBoth.sound z
    constructor
    · intro i j x y
      by_cases b : i=j
      · subst j
        exact ⟨fun _ => ⟨0,s.refl _ x⟩,fun _ => ⟨0,r.refl _ x⟩⟩
      exact e i j x y b
    intro v b m f o i
    by_cases u : Mixed (v.map f)
    · obtain ⟨y,d,t'⟩ := t _ ⟨u,overCap a o,v,⟨m,w,p,b⟩,f,rfl⟩
      have j := transfer t' u e (HistoryZero.old h g (q y d)) id
        (fun _ _ _ _ z => z) (by simpa)
      rw [List.map_id] at j
      exact j.2.1 i
    have j := HistoryInterface.constant r s o (by simpa using HistoryAtom.positive m) u
    exact and_congr Iff.rfl (exists_congr (j i))
  exact (HistoryBoth.alone h g z).mpr (units r s)

#print axioms projected
#print axioms needs
#print axioms one
end HistoryDirect
end Envelope
