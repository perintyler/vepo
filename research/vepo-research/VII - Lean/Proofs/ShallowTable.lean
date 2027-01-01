import ShallowLaw
namespace Envelope
namespace Shallow
open Copies Binary Length Competition
variable {H G : Row} {I : Nat → Prop} {w v s : Word}
  {i j x y z n d B : Nat}

variable {c : Nat} {b : Bool}

def Small (d : Nat) := d=2 ∨ d=3

def toll (d x : Nat) := if x=2 ∨ (x=1 ∧ d=2) then 2 else 1

def tiny (d : Nat) (b : Bool) : Row := fun x c n =>
  x < d ∧ ((c=x ∧ n=0) ∨
    (c=0 ∧ x=1 ∧ n=2) ∨ (c=0 ∧ x=2 ∧ n=1) ∨
    (c=3 ∧ n=toll d x) ∨ (c=4 ∧ x=1 ∧ n=1) ∨
    (c=5 ∧ x≠0 ∧ n=1) ∨
    (c=6 ∧ b=true ∧ n=if x=0 then 2 else 1))

theorem roof (h : Small d) (b : Bool) : Bound (· < d) (tiny d b) 7 := by
  unfold Small at h
  constructor
  · intros;omega
  unfold tiny;grind

theorem uniqueToll (h : Small d) (f : tiny d b x c n) : dist (tiny d b) x c = n := by
  apply Prefix.distIs f
  unfold Small at h
  unfold tiny at *
  grind

theorem shallow (h : Small d) (b : Bool) : Two (· < d) (tiny d b) := by
  unfold Small at h
  refine ⟨⟨fun _ a => ⟨a,.inl ⟨rfl,rfl⟩⟩,?_⟩,?_,?_,?_⟩
  · unfold tiny toll;grind
  · rintro x c _ ⟨n,r⟩
    rw [uniqueToll h r]
    unfold tiny toll at r;grind
  · rintro x y _ _ ⟨n,r⟩ ⟨k,t⟩
    unfold tiny at *;grind
  rintro x y z _ _ ⟨n,r⟩ ⟨k,t⟩
  by_cases e : y=x
  · subst y;exact ⟨k,t⟩
  have f : y=0 ∧ x ≠ 0 := by unfold tiny at r t;grind
  obtain ⟨rfl,ne⟩ := f
  have := r.1
  have g : z=0 ∨ z=3 ∨ (z=6 ∧ b=true) := by unfold tiny at t;grind
  rcases g with rfl|rfl|⟨rfl,rfl⟩
  · exact ⟨n,r⟩
  · exact ⟨toll d x,by unfold tiny;grind⟩
  exact ⟨1,by unfold tiny;grind⟩

theorem drop (a : Small d) : tiny d false = retain (· ≠ 6) (tiny d true) := by
  funext x c n
  apply propext
  unfold retain tiny
  unfold Small at a
  grind

#print axioms shallow

end Shallow
end Envelope
