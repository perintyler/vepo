import KernelGraph
namespace Envelope
namespace Kernel
open Copies Binary Length
variable {w : Word} {i j x y z c d m n k : Nat}

variable {A : Matrix} {b : Bool}

theorem bounded (A d m b) : Bound (· < d) (row A d m b) (roof d m) := by
  constructor
  · unfold roof;intros;omega
  simp only [row,top,hub,roof,allowed];grind

theorem shallow (p : row A d m b x c n) : n ≤ 3 := by
  rcases p with ⟨_,⟨_,_⟩|⟨_,_⟩|⟨_,_⟩|⟨j,_,_,rfl⟩⟩ <;> try omega
  exact (range ..).2

theorem unit (A d m b) : UnitRows (· < d) (row A d m b) := by
  refine ⟨fun _ a => ⟨a,.inl ⟨rfl,rfl⟩⟩,?_⟩
  rintro x c ⟨_,⟨_,_⟩|⟨_,_⟩|⟨_,_⟩|⟨j,_,_,h⟩⟩ <;> try omega
  have := range A x j
  omega

theorem cut (A d m) : row A d m false = retain (· ≠ d) (row A d m true) := by
  funext x c n
  apply propext
  simp only [retain,row,allowed,top,hub]
  grind

theorem access (a : x<d) (h : j≤2*m) :
    row A d m true x (d+j) n ↔ n=fee A x j := by
  constructor
  · rintro ⟨_,⟨_,_⟩|⟨_,_⟩|⟨_,_⟩|⟨y,_,e,r⟩⟩ <;> try omega
    all_goals grind [top,hub]
  intro e
  exact ⟨a,.inr (.inr (.inr ⟨j,⟨h,.inr rfl⟩,rfl,e⟩))⟩

theorem costAt (a : x<d) (h : j≤2*m) : dist (row A d m true) x (d+j) = fee A x j :=
  Prefix.distIs ((access a h).mpr rfl) (fun _ t => Nat.le_of_eq ((access a h).mp t).symm)

theorem viable (o : Over (· < d) w) (h : j≤2*m) : Common (row A d m true) w (d+j) :=
  fun _ e => ⟨_,(access (o _ e) h).mpr rfl⟩

theorem sinks (p : Mixed w) (h : Common (row A d m true) w c) :
    ∃ j, j≤2*m ∧ c=d+j := by
  obtain ⟨x,e,y,f,z⟩ := p
  obtain ⟨k,t⟩ := h x e
  obtain ⟨l,r⟩ := h y f
  simp only [row,allowed,top,hub] at t r
  rcases t.2 with v|v|v|⟨j,_,u⟩
  · grind
  · grind
  · grind
  exact ⟨j,by omega,u.1⟩

theorem varied (p : Picks (row A d m true) w d) : Mixed w := by
  obtain ⟨l,n,t⟩ := p
  obtain ⟨x,h⟩ := List.exists_mem_of_ne_nil w (by intro e;subst w;simp at l)
  obtain ⟨k,y⟩ := common t.1 x h
  have ix := y.1
  apply Classical.byContradiction
  intro no
  have e := List.eq_replicate_of_mem (a:=x) (l:=w)
    (fun _ z => Classical.byContradiction fun ne => no ⟨_,z,x,h,ne⟩)
  have r := repeated (unit A d m true) ix w.length
  have b := t.2 _ _ (show Sum (row A d m true) w x 0 from e.symm ▸ r)
  unfold Before at b;omega

#print axioms sinks
#print axioms cut

end Kernel
end Envelope
