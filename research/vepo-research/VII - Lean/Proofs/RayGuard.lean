import RayPack
namespace Envelope
namespace LiteralTest
namespace Rays
open Menus Winners Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {i j n m c D : Nat} {ts : List Item}

variable {xs ys : List Token} {t : Token}

theorem goodOne (v : basic I t) :
    (∀ z∈packOne D t, allows I D z) ∧ guard D (packOne D t) ∧ size (packOne D t)=1 := by
  cases t with
  | old i => simp [packOne,guard,size,List.filter_cons,real,allows];exact v
  | tick _ => contradiction
  | pair i j d =>
    simp only [basic] at v
    refine ⟨?_,?_,?_⟩
    · intro z m
      rcases List.mem_append.mp m with a|a
      · rw [(List.mem_replicate.mp a).2]
        exact v.1
      rw [List.mem_singleton.mp a]
      exact ⟨v.1,v.2,Nat.min_le_right _ _⟩
    · intro x m
      simp [packOne,List.mem_replicate] at m
      obtain ⟨a,rfl⟩ := m
      exact ⟨j,_,show D≤min d D by omega,by simp [packOne]⟩
    simp [packOne,size,real,List.filter_cons]

theorem good (v : plain I xs) :
    (∀ t∈pack D xs, allows I D t) ∧ guard D (pack D xs) ∧ size (pack D xs)=xs.length := by
  induction xs with
  | nil => simp [pack,guard,size]
  | cons t xs ih =>
    obtain ⟨p,q,r⟩ := goodOne (D:=D) (v t (by simp))
    obtain ⟨a,b,c⟩ := ih (fun _ m => v _ (by simp [m]))
    change (∀ u∈packOne D t++pack D xs, _) ∧ guard D (packOne D t++pack D xs) ∧
      size (packOne D t++pack D xs)=_
    exact ⟨fun u m => (List.mem_append.mp m).elim (p u) (a u),guardPlus q b,
      by rw [sizePlus,r,c,List.length_cons,Nat.add_comm]⟩

theorem sufficient (h : short T D) (g : short U D) (p : test I D T U) :
    basicTest I T U := by
  intro xs v m l c
  obtain ⟨a,b,r⟩ := good (D:=D) v
  obtain ⟨i,k⟩ := m
  have z : hasOld (pack D xs) := ⟨i,List.mem_flatMap.mpr ⟨_,k,by simp [packOne]⟩⟩
  have e (A : Table) (f : short A D) : bill (price A) (pack D xs)=bill (price A) xs :=
    funext fun _ => packLaw f
  simpa only [e _ h,e _ g] using p _ ⟨a,b,z,r.symm ▸ l⟩ c

#print axioms sufficient
end Rays
end LiteralTest
end Envelope
