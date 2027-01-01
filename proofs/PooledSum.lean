import PooledFan
namespace Envelope
namespace ForkPool
open RankedFork AuditWalk Leaves ForkClass KeepTrial
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

def inputs (T : Nat) (w : Word) := w.map (T+·)

theorem shift (g : Bound (visible ids) H T) (b : c<T) (a : u⊆w) :
    Sum (Path (fan ids w T) H) (inputs T u) c n ↔ ∃ m, Sum (avoid ids H) u c m ∧ n=m+u.length := by
  induction u generalizing n with
  | nil => simp [inputs,Sum]
  | cons x u ih =>
    have f := a List.mem_cons_self
    have e : u⊆w := fun _ m => a (List.mem_cons_of_mem _ m)
    change Sum _ ((T+x) :: inputs T u) _ _ ↔ _
    rw [Sum]
    simp only [atTag g f,show c≠T+x by omega,false_and,false_or,ih e,List.length_cons]
    constructor
    · rintro ⟨_,_,⟨p,j,_⟩,⟨q,k,_⟩,_⟩
      exact ⟨p+q,⟨_,_,j,k,rfl⟩,by omega⟩
    rintro ⟨_,⟨p,q,j,k,_⟩,_⟩
    exact ⟨p+1,q+u.length,⟨_,j,rfl⟩,⟨_,k,rfl⟩,by omega⟩

theorem old (g : Bound (visible ids) H T) (m : Many (visible ids)) (a : ids⊆w)
    (s : Sum (Path (fan ids w T) H) (inputs T w) c n) : c<T := by
  apply Classical.byContradiction
  intro h
  have e : ∀ x∈ids, c=T+x := by
    intro x v
    obtain ⟨_,p,_⟩ := entry s (List.mem_map.mpr ⟨_,a v,rfl⟩)
    rcases (atTag g (a v)).mp p with b|⟨_,⟨_,_,_,q⟩,_⟩
    · exact b.1
    exact (h (g.row _ _ _ q).2).elim
  obtain ⟨x,y,u,v,d⟩ := m
  have := e x u
  have := e y v
  omega

#print axioms shift
#print axioms old
end ForkPool
end Envelope
