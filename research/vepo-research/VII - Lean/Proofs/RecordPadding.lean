import RecordRuns
namespace CutModel
namespace Alignment
open Records

theorem witness (k u v : Nat) (a : u≤k) (b : v≤k) :
    advantage (goal k) (ys u) (xs u) (ys (k-u)) [] (xs (k-v)) (ys v) (xs v)=k := by
  have x (i j : Nat) : xs i++xs j=xs (i+j) := List.replicate_append_replicate
  have y (i j : Nat) : ys i++ys j=ys (i+j) := List.replicate_append_replicate
  have h := zig k u v a b
  unfold advantage
  simp only [List.nil_append]
  rw [h,x,y,Nat.add_sub_cancel' a,Nat.sub_add_cancel b,List.append_assoc,x,
      ← List.append_assoc,y,block k u (u+k) (by omega) (by omega),
      block k (k+v) v (by omega) (by omega),block k k k (by omega) (by omega)]
  omega

def pad (n : Nat) (w : Word) := w++List.replicate (n-w.length) none

theorem padded (k : Nat) (s : Word) :
    score (goal k) s=score (goal k) (s.filter Option.isSome) := by
  refine Nat.le_antisymm ?_ (more _ List.filter_sublist)
  obtain ⟨z,⟨a,b⟩,e⟩ := achieve (goal k) s
  have t : z.filter Option.isSome=z := by
    apply List.filter_eq_self.mpr
    intro i m
    have := a.subset m
    simp [goal,ys,xs,List.mem_replicate] at this
    rcases this with ⟨_,rfl⟩|⟨_,rfl⟩ <;> rfl
  have h := b.filter Option.isSome
  rw [t] at h
  rw [← e]
  exact bound _ _ _ ⟨a,h⟩

theorem padAdvantage (k : Nat) (l a p w b q r : Word) (i j m n o d f : Nat) :
    advantage (goal k) (pad i l) (pad j a) (pad m p) (pad n w) (pad o b) (pad d q) (pad f r)=
      advantage (goal k) l a p w b q r := by
  have s (u v x y z : Word) (i j m n o : Nat) :
      score (goal k) ((pad i u++pad j v)++(pad m x++(pad n y++pad o z)))=
      score (goal k) ((u++v)++(x++(y++z))) := by
    rw [padded,padded k ((u++v)++(x++(y++z)))]
    simp [pad]
  simp only [advantage,s]

#print axioms witness
#print axioms padAdvantage
end Alignment
end CutModel
