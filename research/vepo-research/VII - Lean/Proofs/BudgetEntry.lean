import BudgetMap
namespace Envelope
namespace HistoryCaps
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {B d k m i j n a b c x y z t : Nat}

theorem chooseEntry (s : Separate I H E) (h : ¬E.fresh c) :
    ∃ f : Nat → Nat, ∀ x n, Path E H x c n →
      I (f x) ∧ ∃ a b, Entry I E x (f x) a ∧ H (f x) c b ∧ a+b≤n := by
  classical
  have best : ∀ x, ∃ i, ∀ n, Path E H x c n →
      I i ∧ ∃ a b, Entry I E x i a ∧ H i c b ∧ a+b≤n := by
    intro x
    by_cases p : ∃ n, Path E H x c n
    · obtain ⟨n,r,v⟩ := least p
      obtain ⟨i,a,b,l,u,t,rfl⟩ := splitPath s h r
      exact ⟨i,fun m z => ⟨l,a,b,u,t,v m z⟩⟩
    exact ⟨0,fun n e => (p ⟨n,e⟩).elim⟩
  exact ⟨fun x => Classical.choose (best x),fun x => Classical.choose_spec (best x)⟩

theorem coherent (s : Separate I H E) (h : ¬E.fresh c) :
    ∃ f : Nat → Nat, ∀ w n, Sum (Path E H) w c n →
      ∃ a b, Over I (w.map f) ∧ Lift E w (w.map f) a ∧ Sum H (w.map f) c b ∧ a+b≤n := by
  obtain ⟨f,t⟩ := chooseEntry s h
  refine ⟨f,?_⟩
  intro w
  induction w with
  | nil =>
    intro n u
    exact ⟨0,0,by simp [Over],by simp [Lift,Sum],rfl,by omega⟩
  | cons x w ih =>
    rintro n ⟨j,k,p,r,rfl⟩
    obtain ⟨v,a,b,e,u,l⟩ := t x j p
    obtain ⟨g,y,o,z,q,d⟩ := ih k r
    refine ⟨a+g,b+y,by simpa [Over,v] using o,?_,⟨_,_,u,q,rfl⟩,by omega⟩
    rintro G c m ⟨s,t,m,h,rfl⟩
    exact ⟨_,_,glue e m,z G _ _ h,by omega⟩

#print axioms chooseEntry
#print axioms coherent
end HistoryCaps
end Envelope
