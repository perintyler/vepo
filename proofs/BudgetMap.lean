import BoundedLaw
namespace Envelope
namespace HistoryCaps
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {B d k m i j n a b c x y z t : Nat}

def Fits (d m : Nat) (w : Word) :=
  w.eraseDups.length≤d ∧ w.length≤m

theorem monotone (s : v.Sublist w) (p : Fits d m w) : Fits d m v := by
  refine ⟨Nat.le_trans ((Arms.distinct v).length_le_of_subset ?_) p.1,
    Nat.le_trans s.length_le p.2⟩
  exact fun _ h => List.mem_eraseDups.mpr (s.subset (List.mem_eraseDups.mp h))

theorem image (f : Nat → Nat) (p : Fits d m w) : Fits d m (w.map f) := by
  have h : (w.map f).eraseDups⊆w.eraseDups.map f := by
    intro x v
    obtain ⟨a,u,rfl⟩ := List.mem_map.mp (List.mem_eraseDups.mp v)
    exact List.mem_map.mpr ⟨a,List.mem_eraseDups.mpr u,rfl⟩
  have := (Arms.distinct _).length_le_of_subset h
  simp only [List.length_map] at this
  exact ⟨Nat.le_trans this p.1,by simpa using p.2⟩

theorem reduced (p : Fits d m w) : Fits d m (maxima H w) :=
  monotone (List.filter_sublist.trans (MaxKey.dedupSub w)) p

#print axioms image
#print axioms reduced
end HistoryCaps
end Envelope
