import RecordLCS
namespace CutModel
namespace Alignment
open Records

def dist (u v : Word) := u.length + v.length - 2*score u v

theorem costLaw (u v : Word) : Least v u (dist u v) := by
  obtain ⟨z,⟨a,b⟩,e⟩ := achieve u v
  have := a.length_le
  have h := b.length_le
  constructor
  · exact ⟨z,b,a,by unfold dist;omega⟩
  rintro d ⟨q,t,s,p⟩
  have := bound u v q ⟨s,t⟩
  unfold dist
  omega

theorem mono {u v : Word} (h : u.Sublist v) (w : Word) : score u w≤score v w := by
  obtain ⟨z,⟨a,b⟩,e⟩ := achieve u w
  rw [← e]
  exact bound _ _ _ ⟨a.trans h,b⟩

theorem unite {u v t : Word} (a : u.Sublist t) (b : v.Sublist t) :
    ∃ w, u.Sublist w ∧ v.Sublist w ∧ w.Sublist t ∧ w.length≤u.length+v.length ∧
      ∀ c∈w, c∈u ∨ c∈v := by
  induction t generalizing u v with
  | nil =>
    simp at a b
    subst u v
    exact ⟨[],by simp⟩
  | cons c t ih =>
    rcases List.sublist_cons_iff.mp a with p|⟨u,rfl,p⟩ <;>
      rcases List.sublist_cons_iff.mp b with q|⟨v,rfl,q⟩ <;>
      obtain ⟨w,i,j,h,l,m⟩ := ih p q
    · exact ⟨w,i,j,h.cons _,l,m⟩
    · refine ⟨c::w,i.cons _,j.cons_cons _,h.cons_cons _,by simp;omega,?_⟩
      simp only [List.mem_cons]
      grind
    · refine ⟨c::w,i.cons_cons _,j.cons _,h.cons_cons _,by simp;omega,?_⟩
      simp only [List.mem_cons]
      grind
    refine ⟨c::w,i.cons_cons _,j.cons_cons _,h.cons_cons _,by simp;omega,?_⟩
    simp only [List.mem_cons]
    grind

#print axioms costLaw
#print axioms unite
end Alignment
end CutModel
