import InfluenceWidth
namespace Multilinear
namespace Quadratic
open Influence Cut
variable {i j n k d p q r : Nat} {f g : Signal} {x s : Word}

def front (f : Signal) : Signal := fun x => f x.tail
def back (f : Signal) : Signal := fun x => f x.dropLast

theorem padLeft (a : degreeLE n d f) : degreeLE (n+1) d (front f) := by
  apply (degreeLaw _ _ _).mpr
  intro s m h
  cases s with
  | nil => simp at m
  | cons b s =>
    cases b
    · exact (degreeLaw _ _ _).mp a s (by simpa using m) (by simpa using h)
    rw [coeff,show delta (front f)=(fun _ => 0) by funext x;simp [delta,front,Rat.sub_self],
      coeffLinear.1]

theorem padRight (a : degreeLE n d f) : degreeLE (n+1) d (back f) := by
  apply (degreeLaw _ _ _).mpr
  intro s m h
  rcases List.eq_nil_or_concat s with rfl|⟨s,b,rfl⟩
  · simp at m
  simp only [List.concat_eq_append,List.length_append,List.length_cons,List.length_nil,
    Nat.add_right_cancel_iff] at m
  rw [List.concat_eq_append,coeffSplit]
  cases b
  · simp only [coeff,branch,back,List.dropLast_concat]
    exact (degreeLaw _ _ _).mp a s m (by simpa [List.concat_eq_append,List.count_append] using h)
  simp only [coeff,delta,back,List.dropLast_concat,Rat.sub_self]

theorem unpadLeft (a : Cut.width (p+1) q (front f) k) : Cut.width p q f k := by
  obtain ⟨fs,l,r⟩ := a
  let op (u : Signal) := branch u false
  have e : linear op := ⟨rfl,fun _ _ => rfl,fun _ _ => rfl⟩
  refine ⟨fs.map op,by simpa using l,?_⟩
  intro y v
  obtain ⟨u,w,z⟩ := r y v
  exact ⟨_,spanMap e w,fun x m => z (false::x) (member.mpr (by simp [member.mp m]))⟩

theorem unpadRight (a : Cut.width p (q+1) (back f) k) : Cut.width p q f k := by
  obtain ⟨fs,l,r⟩ := a
  refine ⟨fs,l,?_⟩
  intro y v
  obtain ⟨u,w,z⟩ := r (y++[false]) (member.mpr (by simp [member.mp v]))
  refine ⟨_,w,?_⟩
  intro x m
  rw [z x m,table,back,← List.append_assoc,List.dropLast_concat]
  rfl

#print axioms padRight
#print axioms unpadLeft
end Quadratic
end Multilinear
