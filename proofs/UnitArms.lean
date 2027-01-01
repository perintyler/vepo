import DepthSwitch
namespace Envelope
namespace Arms

/-- Two arms, one common endpoint. Positions 1 through d-1 are private. -/
def pos (d x i : Nat) := if i=d then 2 else if i=0 then x else 3+2*i+x
def Edge (d u v : Nat) :=
  ∃ x i, tips x ∧ i < d ∧ u=pos d x i ∧ v=pos d x (i+1)

inductive Walk (d : Nat) : Nat → Nat → Nat → Prop
  | nil {x} : Walk d x x 0
  | cons {u v z n} : Edge d u v → Walk d v z n → Walk d u z (n+1)

def history (d : Nat) : Row := fun x c n => tips x ∧ Walk d x c n
def bound (d : Nat) := 2*d+6
def height (d u : Nat) := if u=2 then 0 else bound d - u

variable {d x c i n : Nat}

theorem dag (d : Nat) : ∀ u v, Edge d u v →
    u < bound d ∧ v < bound d ∧ height d v < height d u := by
  rintro _ _ ⟨a,j,p,l,rfl,rfl⟩
  unfold tips at p
  unfold height bound pos
  repeat' first | omega | split

theorem start (h : 0 < d) (x : Nat) : pos d x 0 = x := by simp [pos,show 0 ≠ d by omega]

theorem path (tx : tips x) (l : i ≤ d) :
    Walk d (pos d x i) c n ↔ i+n ≤ d ∧ c=pos d x (i+n) := by
  induction n generalizing i with
  | zero =>
    simp only [Nat.add_zero,l,true_and]
    exact ⟨fun h => by cases h; rfl,fun eq => eq.symm ▸ .nil⟩
  | succ n ih =>
    constructor
    · intro r
      cases r with
      | cons f w =>
       obtain ⟨a,j,t,p,e,rfl⟩ := f
       have u : i=j ∧ x=a := by
         unfold tips at tx t
         unfold pos at e
         split at e <;> repeat' first | omega | split at e
       obtain ⟨rfl,rfl⟩ := u
       have v := (ih (i:=i+1) (by omega)).mp w
       rw [show i+(n+1)=i+1+n by omega]
       exact v
    · rintro ⟨p,e⟩
      refine .cons (v:=pos d x (i+1)) ⟨x,i,tx,by omega,rfl,rfl⟩ ((ih (by omega)).mpr ?_)
      exact ⟨by omega,by rwa [show i+1+n=i+(n+1) by omega]⟩

theorem exact (a : 0 < d) (tx : tips x) :
    history d x c n ↔ n ≤ d ∧ c=pos d x n := by
  have m := path (i:=0) (n:=n) (c:=c) tx (Nat.zero_le d)
  rw [start a,Nat.zero_add] at m
  exact ⟨fun p => m.mp p.2,fun p => ⟨tx,m.mpr p⟩⟩

theorem bounded (a : 0 < d) : Bound tips (history d) (bound d) := by
  refine ⟨fun x t => by unfold tips at t; unfold bound;omega,fun x c n m => ⟨m.1,?_⟩⟩
  have t := m.1
  obtain ⟨l,rfl⟩ := (exact a t).mp m
  unfold tips at t
  unfold bound pos
  repeat' first | omega | split

theorem diagonal (a : 0 < d) : UnitRows tips (history d) := by
  refine ⟨fun _ t => ⟨t,.nil⟩,?_⟩
  intro y z h
  have e := ((exact a h.1).mp h).2
  rw [start a] at e
  exact e.symm

theorem embed (a : 0 < d) (h : arms d x c n) : history d x c n := by
  apply (exact a h.1).mpr
  rcases h.2 with ⟨rfl,rfl⟩|⟨rfl,rfl⟩
  · exact ⟨by omega,(start a _).symm⟩
  · simp [pos]

#print axioms dag
#print axioms path
end Arms
end Envelope
