import CutCompact
namespace CutModel
namespace Residue

def eventually : Family := fun x => ∃ n, ∀ i, n≤i → x i=false
def exceptAt (i : Nat) : Bits := fun j => decide (j≠i)
def enlarged : Family := fun x => eventually x ∨ x=exceptAt 0 ∨ x=exceptAt 1

theorem smallSuperset {T : Family} (a : ∀ x, eventually x → T x) : Small T := by
  apply (shortLaw T).mpr
  refine ⟨⟨fun _ => false,a _ ⟨0,fun _ _ => rfl⟩⟩,?_⟩
  intro x y z _ _ _ l p
  have bound (ps : Tests) : ∃ n, ∀ i b, gave ps i b → i<n := by
    induction ps with
    | nil => exact ⟨0,by simp [gave]⟩
    | cons u us ih =>
      obtain ⟨n,t⟩ := ih
      refine ⟨n+u.1+1,?_⟩
      intro i b m
      rcases List.mem_cons.mp m with rfl|h
      · simp;omega
      have := t i b h
      omega
  obtain ⟨n,u⟩ := bound l
  refine ⟨fun i => if i<n then maj x y z i else false,a _ ⟨n,?_⟩,?_⟩
  · intro i h
    simp [Nat.not_lt.mpr h]
  intro i b h
  simp [u i b h,p i b h]

theorem fails : Small enlarged ∧ ¬Majority enlarged := by
  refine ⟨smallSuperset (fun _ h => .inl h),?_⟩
  intro a
  have p := a (exceptAt 0) (exceptAt 1) (fun _ => false)
    (.inr (.inl rfl)) (.inr (.inr rfl)) (.inl ⟨0,fun _ _ => rfl⟩)
  rcases p with ⟨n,t⟩|u|v
  · have := t (n+2) (by omega)
    simp [maj,exceptAt] at this
  · have := congrFun u 1
    contradiction
  have := congrFun v 0
  contradiction

theorem infinite : Small eventually ∧ Majority eventually ∧ ¬Compact eventually := by
  have m : Majority eventually := by
    rintro x y z ⟨a,f⟩ ⟨b,g⟩ ⟨c,h⟩
    refine ⟨a+b+c,?_⟩
    intro i u
    simp [maj,f i (by omega),g i (by omega)]
  have a : Small eventually := smallSuperset (fun _ h => h)
  refine ⟨a,m,?_⟩
  intro c
  have t := (fullLaw _).mpr ⟨((shortLaw _).mp a).1,m,c⟩
  obtain ⟨x,⟨n,p⟩,q⟩ := (t (fun _ b => b=true)).mpr (by
    rintro i u j v rfl rfl
    refine ⟨fun k => decide (k=i ∨ k=j),⟨i+j+1,?_⟩,by simp,by simp⟩
    intro k u
    simp [show k≠i by omega,show k≠j by omega])
  have := q n true rfl
  rw [p n (Nat.le_refl n)] at this
  contradiction

#print axioms fails
#print axioms infinite
end Residue
end CutModel
