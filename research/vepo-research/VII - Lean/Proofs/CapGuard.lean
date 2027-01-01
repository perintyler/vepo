import CapFocus
namespace Envelope
namespace Capping
open Copies Cells
variable {H G A : Row} {I : Nat → Prop} {w u : Word} {n j d : Nat}

def Guard (I : Nat → Prop) (H G A : Row) :=
  ∀ x, I x → ∀ j n, A x j n → Reach G x j ∧
    (dist G x j ≤ n ∨ ∀ d, Used I H x d → Before (dist H x d) d n j)

theorem separate (g : Guard I H G A) (o : Over I w) (s : Sum A w j n) :
    Common G w j ∧ (cost G w j ≤ n ∨ ∃ u, u ⊆ w ∧ ∀ d, (∀ x ∈ w, Used I H x d) →
      Before (cost H w d + cost G u j) d (n + cost H u d) j) := by
  induction w generalizing n with
  | nil => exact ⟨by simp [Common],.inl (Nat.zero_le _)⟩
  | cons x w ih =>
    obtain ⟨i,r,t,v,rfl⟩ := s
    obtain ⟨y,f⟩ := g x (o x (by simp)) j i t
    obtain ⟨b,l⟩ := ih (fun _ m => o _ (List.mem_cons_of_mem _ m)) v
    refine ⟨List.forall_mem_cons.mpr ⟨y,b⟩,?_⟩
    have eq (U : Row) (v : Word) (c : Nat) :
        cost U (x::v) c = dist U x c + cost U v c := rfl
    rcases f with a|a
    · rcases l with h|⟨u,p,q⟩
      · exact .inl (Nat.add_le_add a h)
      refine .inr ⟨x::u,List.cons_subset_cons _ p,fun d h => ?_⟩
      have := q d (fun i m => h i (List.mem_cons_of_mem _ m))
      simp only [eq,Before] at *
      omega
    rcases l with h|⟨u,p,q⟩
    · refine .inr ⟨w,List.subset_cons_of_subset _ (fun _ m => m),fun d m => ?_⟩
      have := a d (m x (by simp))
      simp only [eq,Before] at *
      omega
    refine .inr ⟨u,List.subset_cons_of_subset _ p,fun d m => ?_⟩
    have := a d (m x (by simp))
    have := q d (fun i z => m i (List.mem_cons_of_mem _ z))
    simp only [eq,Before] at *
    omega

theorem challenge (a : Pure I H G) (g : Guard I H G A)
    (o : Over I w) (l : 2 ≤ w.length) : Improves A H w := by
  intro j n s
  obtain ⟨r,h|⟨u,z,q⟩⟩ := separate g o s
  · obtain ⟨d,m,t⟩ := attain (realize r)
    have := t.2 _ _ (realize r)
    exact ⟨d,m,((a w o l d m).mpr t).1,by unfold Before at *;omega⟩
  obtain ⟨d,f,y,k⟩ := focus a o l r z
  have := q d k
  exact ⟨d,_,realize f,by unfold Before at *;omega⟩

theorem safe (a : Pure I H G) (g : Guard I H G A) (t : Delay I A G) :
    Pure I H A := by
  intro w o l j n
  have y := challenge a g o l
  have z : Improves H A w := by
    intro i k s
    obtain ⟨c,m,b⟩ := attain s
    obtain ⟨d,r,v,e⟩ := forward t o _ _ ((a w o l c m).mp b).1
    have h := b.2 _ _ s
    exact ⟨d,r,v,by unfold Before at *;omega⟩
  exact ⟨transfer z y,transfer y z⟩

#print axioms safe
end Capping
end Envelope
