import CountAssign
namespace Envelope
namespace HistoryCounts
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryKCost

def counts (w : Word) := w.eraseDups.map fun i => w.count i
def scale (n : Nat) (l : Word) := l.map (n * ·)

theorem scaled (n : Nat) (w : Word) :
    scale n (counts w)=w.eraseDups.map (fun i => n*w.count i) := by
  simp [scale,counts,Function.comp_def]

theorem byCounts (a : Mixed u) (b : Mixed v) :
    Profile u v ↔ (scale v.length (counts u)).Perm (scale u.length (counts v)) := by
  rw [scaled,scaled]
  constructor
  · rintro ⟨f,h,r⟩
    have n : Named u.eraseDups f :=
      fun i p j q => h i (List.mem_eraseDups.mp p) j (List.mem_eraseDups.mp q)
    have p : (u.eraseDups.map f).Perm v.eraseDups := by
      apply (List.perm_ext_iff_of_nodup (namedMap n (Arms.distinct _)) (Arms.distinct _)).mpr
      intro i
      simp only [List.mem_map,List.mem_eraseDups]
      rw [← List.mem_map]
      exact ⟨fun t => HistoryCover.support r (positive b) t,fun t => onto a r t⟩
    have t := p.map (fun i => u.length*v.count i)
    rw [List.map_map] at t
    refine Eq.mp ?_ t
    congr 1
    apply List.map_congr_left
    intro i l
    have x := r (f i)
    rw [List.length_map,countAt (fun j q => h j q i (List.mem_eraseDups.mp l))] at x
    exact x.symm
  intro r
  obtain ⟨f,p,h⟩ := assign (Arms.distinct u) r
  have e : width u=width v := by simpa [width] using p.length_eq
  have t : v⊆u.map f := by
    intro i x
    obtain ⟨j,l,rfl⟩ := List.mem_map.mp (p.symm.subset (List.mem_eraseDups.mpr x))
    exact List.mem_map_of_mem (List.mem_eraseDups.mp l)
  have n := injective e t
  refine ⟨f,n,?_⟩
  intro i
  rw [List.length_map]
  by_cases x : i∈u.map f
  · obtain ⟨j,l,rfl⟩ := List.mem_map.mp x
    rw [countAt (fun z q => n z q j l)]
    exact h j (List.mem_eraseDups.mpr l)
  simp [List.count_eq_zero_of_not_mem x,
    List.count_eq_zero_of_not_mem (show i∉v from fun y => x (t y))]

#print axioms byCounts
end HistoryCounts
end Envelope
