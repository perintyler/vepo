import RewireFrozen
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Spares
variable {u v : Nat}
def ends (i j x : Nat) := x=i ∨ x=j
def Sink (E : Graph) (j : Nat) := ∀ z, ¬E j z

theorem active (t : Near E i j n) (a : I i) (b : I j) : Marks I E i j n := by
  refine ⟨⟨i::List.replicate (n+1) j,?_,detect (units _ _) b ⟨a,t.1⟩,by simp⟩,t⟩
  intro x h
  simp [List.mem_replicate] at h
  rcases h with rfl|rfl <;> assumption

theorem still (a : Sink E j) (r : Route E j c n) : c=j ∧ n=0 := by
  cases r with
  | self => exact ⟨rfl,rfl⟩
  | step e => exact False.elim (a _ e)

theorem target (t : Near E i j n) (s : Near F i j n)
    (r : Sum (row (ends i j) E) w j a) :
    ∃ k, Sum (row (ends i j) F) w j k ∧ k≤a := by
  induction w generalizing a with
  | nil => exact ⟨a,r,Nat.le_refl _⟩
  | cons x w ih =>
    obtain ⟨l,b,⟨v,p⟩,z,rfl⟩ := r
    obtain ⟨k,q,u⟩ := ih z
    rcases v with rfl|rfl
    · exact ⟨n+k,⟨_,_,⟨.inl rfl,s.1⟩,q,rfl⟩,Nat.add_le_add (t.2 _ p) u⟩
    exact ⟨0+k,⟨_,_,⟨.inr rfl,.self _⟩,q,rfl⟩,by omega⟩

theorem improve (t : Near E i j n) (s : Near F i j n) (a : Sink E j)
    (o : Over (ends i j) w) :
    Improves (row (ends i j) E) (row (ends i j) F) w := by
  intro c m r
  by_cases u : j∈w
  · obtain ⟨_,p,_⟩ := Cells.site r u
    obtain rfl := (still a p.2).1
    obtain ⟨k,z,b⟩ := target t s r
    exact ⟨_,_,z,by unfold Before;omega⟩
  have w1 : w=List.replicate w.length i :=
    (List.eq_replicate_iff.mpr ⟨rfl,fun x h => (o x h).resolve_right (by grind)⟩)
  by_cases g : w=[]
  · subst w
    exact ⟨c,m,r,by unfold Before;omega⟩
  obtain ⟨x,v⟩ := List.exists_mem_of_ne_nil w g
  obtain rfl : x=i := (o x v).resolve_right (by grind)
  obtain ⟨k,p,l⟩ := Cells.site r v
  refine ⟨x,0,?_,?_⟩
  · rw [w1]
    exact repeated (units _ _) (.inl rfl) _
  by_cases z : k=0
  · have := (units _ E).zero _ _ (z ▸ p)
    unfold Before;omega
  exact .inl (by omega)

theorem pureEnds (t : Near E i j n) (s : Near F i j n) (a : Sink E j) (b : Sink F j) :
    Pure (ends i j) (row (ends i j) E) (row (ends i j) F) := by
  intro w o _ _ _
  have g := improve t s a o
  have h := improve s t b o
  exact ⟨transfer g h,transfer h g⟩

#print axioms pureEnds
end Spares
end Rewire
end Envelope
