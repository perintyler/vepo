import CutPacking
namespace CutModel

def branches (D : SetList) : List Region := (worlds D).map fun v => ⟨D,v⟩

theorem optimal {fs : List File} {D : SetList} (m : Minimum (signs fs) D) :
    Cover fs (branches D) ∧ (branches D).length=2^D.length ∧
      ∀ rs, Cover fs rs → 2^D.length≤rs.length := by
  refine ⟨⟨?_,?_⟩,by simp [branches,population],fun _ h => lower m h⟩
  · intro r h
    obtain ⟨v,_,rfl⟩ := List.mem_map.mp h
    exact ⟨m.1,(pinLaw ..).mpr m.2.1⟩
  intro x
  obtain ⟨v,t,p⟩ := coversPins D x
  exact ⟨_,List.mem_map_of_mem t,p⟩

theorem descend (E : Signs) (A : SetList) (n : A.Nodup) (a : Balanced (delete E A)) :
    ∃ D, Minimum E D := by
  classical
  by_cases h : ∃ U : SetList, U.Nodup ∧ Balanced (delete E U) ∧ U.length<A.length
  · obtain ⟨U,p,q,b⟩ := h
    exact descend E U p q
  exact ⟨A,n,a,fun U p q => Nat.le_of_not_gt (fun b => h ⟨U,p,q,b⟩)⟩
termination_by A.length

theorem total (fs : List File) : ∃ D, Minimum (signs fs) D := by
  have bound (ks : List Pair) : ∃ n, ∀ p∈ks, p.1<n := by
    induction ks with
    | nil => exact ⟨0,by simp⟩
    | cons p ps ih =>
      obtain ⟨m,h⟩ := ih
      refine ⟨m+p.1+1,?_⟩
      intro q t
      rcases List.mem_cons.mp t with rfl|u
      · omega
      have := h q u
      omega
  obtain ⟨n,t⟩ := bound (keys fs)
  apply descend _ (List.range n) List.nodup_range
  apply (balance _).mp
  refine ⟨fun _ => false,?_⟩
  rintro i j b ⟨a,_,p,_⟩
  exact False.elim (a (List.mem_range.mpr (t (i,j) p)))

#print axioms optimal
#print axioms total
end CutModel
