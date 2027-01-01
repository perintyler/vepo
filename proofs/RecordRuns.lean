import RecordOuter
namespace CutModel
namespace Alignment
open Records

def xs (n : Nat) : Word := List.replicate n (some 0)
def ys (n : Nat) : Word := List.replicate n (some 1)
def goal (k : Nat) := xs (2*k)++ys (2*k)

theorem block (k m n : Nat) (a : m≤2*k) (b : n≤2*k) :
    score (goal k) (ys m++xs n)=max m n := by
  have p : (ys m).Sublist (goal k) :=
    ((List.replicate_sublist_replicate _).mpr a).trans (List.sublist_append_right ..)
  have q : (xs n).Sublist (goal k) :=
    ((List.replicate_sublist_replicate _).mpr b).trans (List.sublist_append_left ..)
  have l := bound _ _ _ ⟨p,List.sublist_append_left _ (xs n)⟩
  have r := bound _ _ _ ⟨q,List.sublist_append_right (ys m) _⟩
  have h : (goal k).Pairwise (fun c d => c≠some 1 ∨ d≠some 0) := by
    simp [goal,xs,ys,List.pairwise_append,List.pairwise_replicate,List.mem_replicate]
  obtain ⟨z,⟨g,i⟩,e⟩ := achieve (goal k) (ys m++xs n)
  obtain ⟨s,t,rfl,u,v⟩ := splitWord i
  have c := (List.pairwise_append.mp (h.sublist g)).2.2
  obtain ⟨j,o,rfl⟩ := List.sublist_replicate_iff.mp u
  obtain ⟨d,f,rfl⟩ := List.sublist_replicate_iff.mp v
  have w : j=0 ∨ d=0 := by
    by_cases x : j=0
    · exact Or.inl x
    by_cases y : d=0
    · exact Or.inr y
    have := c (some 1) (by simp [x]) (some 0) (by simp [y])
    simp at this
  simp only [List.length_append,List.length_replicate] at e
  rw [show (ys m).length=m by simp [ys]] at l
  rw [show (xs n).length=n by simp [xs]] at r
  omega

theorem zig (k u v : Nat) (a : u≤k) (b : v≤k) :
    score (goal k) ((ys u++xs u)++(ys v++xs v))=u+v := by
  have c := cap (goal k) (ys u++xs u) (ys v++xs v)
  rw [block k u u (by omega) (by omega),block k v v (by omega) (by omega)] at c
  have p : (ys u++ys v).Sublist (goal k) := by
    rw [ys,ys,List.replicate_append_replicate]
    exact ((List.replicate_sublist_replicate _).mpr (by omega : u+v≤2*k)).trans
      (List.sublist_append_right ..)
  have q := bound _ _ _ ⟨p,(List.sublist_append_left _ (xs u)).append
    (List.sublist_append_left _ (xs v))⟩
  rw [List.length_append,show (ys u).length=u by simp [ys],show (ys v).length=v by simp [ys]] at q
  omega

#print axioms block
#print axioms zig
end Alignment
end CutModel
