import RewireSinks
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
namespace Example
variable {u v : Bool}

theorem restricted (p : 3∈w) (q : 4∈w) :
    Sum (graph u) w c n ↔ Sum (core u) w c n := by
  by_cases t : c∈Atomic.trio
  · exact Cells.sameSum (fun _ _ => lookupCore t)
  constructor
  · intro h
    obtain ⟨_,a,_⟩ := Cells.site h p
    obtain ⟨_,b,_⟩ := Cells.site h q
    exact False.elim (t (shared a b))
  intro h
  obtain ⟨_,a,_⟩ := Cells.site h p
  simp [core,Duel.Data.row,Duel.Data.restrict,t] at a

theorem selfSum (p : vis x) (h : ∀ i∈w, i=x) : Sum (graph u) w x 0 := by
  induction w with
  | nil => rfl
  | cons i w ih =>
    have e := h i (by simp)
    subst i
    exact ⟨0,0,⟨p,.self _⟩,ih (fun j t => h _ (by simp [t])),rfl⟩

theorem uniform (p : x∈w) (t : vis x) (h : ∀ i∈w, i=x) :
    Improves (graph u) (graph v) w := by
  intro d n s
  obtain ⟨k,a,b⟩ := Cells.site s p
  refine ⟨x,0,selfSum t h,?_⟩
  by_cases e : k=0
  · have z := (units vis (arc u)).zero _ _ (e ▸ a)
    unfold Before;omega
  exact Or.inl (by omega)

theorem better (o : Over vis w) (l : 2≤w.length) :
    Improves (graph u) (graph v) w := by
  obtain ⟨i,m⟩ := List.exists_mem_of_ne_nil w (by intro e;subst w;simp at l)
  have p (j) (h : j ∈ w) : j=3 ∨ j=4 := by simpa [vis] using o j h
  by_cases g : 3∈w
  · by_cases t : 4∈w
    · intro c n s
      obtain ⟨d,k,a,b⟩ := Atomic.beats (u:=u) (v:=v) (ids:=[3,4]) o c n
        ((restricted g t).mp s)
      exact ⟨d,k,(restricted g t).mpr a,b⟩
    exact uniform g (o 3 g) (by grind)
  exact uniform m (o i m) (by grind)

theorem pure : Pure vis (graph false) (graph true) :=
  fun _ o l _ _ => ⟨transfer (better o l) (better o l),transfer (better o l) (better o l)⟩

theorem equal : Substitutable vis (graph false) (graph true) :=
  (full (bounded _) (bounded _) (units _ _) (units _ _)).mpr pure

#print axioms equal
end Example
end Rewire
end Envelope
