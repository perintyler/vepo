import LongDistance
namespace Envelope
namespace HistoryLong
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon
variable {on detour : Bool}

theorem small (q : Legal Visible E) (s : Separate Visible (chain k) E)
    (p : Sum (Path E (chain k)) w c n) (e : c≠1) (t : Fits d E.fresh) :
    n≤w.length*d := by
  induction w generalizing n with
  | nil => simpa [Sum] using p
  | cons x w ih =>
    obtain ⟨a,b,f,r,rfl⟩ := p
    rw [List.length_cons,Nat.succ_mul,Nat.add_comm a]
    exact Nat.add_le_add (ih r) (short q s f e t)

theorem move (j : Nat) (p : Path E (chain k) x y n) :
    ∃ m, Path E (chain j) x y m ∧ (n<k → m=n) := by
  induction p with
  | old p =>
    obtain ⟨a,b|⟨rfl,rfl,rfl⟩⟩ := p
    · exact ⟨_,.old ⟨a,.inl b⟩,fun _ => rfl⟩
    exact ⟨j,.old ⟨a,.inr ⟨rfl,rfl,rfl⟩⟩,by omega⟩
  | self f => exact ⟨_,.self f,fun _ => rfl⟩
  | step f z _ ih =>
    obtain ⟨_,p,e⟩ := ih
    exact ⟨_,.step f z p,by omega⟩

theorem shift (j : Nat) (p : Sum (Path E (chain k)) w c n) :
    ∃ m, Sum (Path E (chain j)) w c m ∧ (n<k → m=n) := by
  induction w generalizing n with
  | nil => exact ⟨_,p,fun _ => rfl⟩
  | cons x w ih =>
    obtain ⟨a,b,y,z,rfl⟩ := p
    obtain ⟨i,u,h⟩ := move j y
    obtain ⟨m,v,g⟩ := ih z
    exact ⟨i+m,⟨i,m,u,v,rfl⟩,by omega⟩

theorem cheap (j : Nat) (p : Sum (Path E (chain k)) w c n) (l : n<k) :
    Sum (Path E (chain j)) w c n := by
  obtain ⟨m,r,e⟩ := shift j p
  rwa [← e l]

#print axioms small
#print axioms move
#print axioms shift
#print axioms cheap
end HistoryLong
end Envelope
