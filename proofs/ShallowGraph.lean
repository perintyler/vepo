import ShallowTable
namespace Envelope
namespace Shallow
open Copies Binary Length Competition
variable {H G : Row} {I : Nat → Prop} {w v s : Word}
  {i j x y z n d B : Nat}

variable {c : Nat} {b : Bool}

def edge (d : Nat) (b : Bool) (x y : Nat) :=
  tiny d b x y 1 ∨ (x=3 ∧ b=true ∧ y=6) ∨ (x=4 ∧ (y=0 ∨ (y=3 ∧ d=2)))

def grade (x : Nat) := if x=1 ∨ x=2 then 0 else if x=4 then 1
  else if x=0 then 2 else if x=3 then 3 else 4

theorem ascending (h : Small d) (a : edge d b x y) :
    x<7 ∧ y<7 ∧ grade x < grade y := by
  unfold Small at h
  unfold edge tiny toll at a
  unfold grade;grind

inductive PathTo (d : Nat) (b : Bool) (x : Nat) : Nat → Nat → Prop
  | start : PathTo d b x x 0
  | next {y z n : Nat} : PathTo d b x y n → edge d b y z → PathTo d b x z (n+1)

theorem reaches (a : Small d) (t : tiny d b x c n) : PathTo d b x c n := by
  unfold Small at a
  have f : n=0 ∨ n=1 ∨ n=2 := by unfold tiny toll at t;grind
  rcases f with rfl|rfl|rfl
  · have e := (shallow a b).unit.zero _ _ t
    subst c;exact .start
  · exact .next .start (.inl t)
  have v : (x=1 ∧ c=0) ∨ (x=2 ∧ c=3) ∨ (x=1 ∧ d=2 ∧ c=3) ∨
      (x=0 ∧ c=6 ∧ b=true) := by unfold tiny toll at t;grind
  have p := t.1
  rcases v with ⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl,rfl⟩|⟨rfl,rfl,rfl⟩
  · exact .next (.next .start (.inl (show tiny d b 1 4 1 from by simp [tiny,p]))) (.inr (.inr ⟨rfl,.inl rfl⟩))
  · exact .next (.next .start (.inl (show tiny d b 2 0 1 from by simp [tiny,p]))) (.inl (by simp [tiny,toll];omega))
  · exact .next (.next .start (.inl (show tiny 2 b 1 4 1 from by simp [tiny]))) (.inr (.inr ⟨rfl,.inr ⟨rfl,rfl⟩⟩))
  exact .next (.next .start (.inl (show tiny d true 0 3 1 from by simp [tiny,toll,p]))) (.inr (.inl ⟨rfl,rfl,rfl⟩))

theorem pathCost (h : Small d) (a : x<d) (t : PathTo d b x c n) :
    ∃ k, tiny d b x c k ∧ k ≤ n := by
  induction t with
  | start => exact ⟨0,⟨a,.inl ⟨rfl,rfl⟩⟩,Nat.le_refl _⟩
  | @next y z n _ f ih =>
    obtain ⟨k,r,g⟩ := ih
    by_cases iy : y<d
    · have e : tiny d b y z 1 := by unfold edge at f;unfold Small at h;grind
      obtain ⟨j,p⟩ := (shallow h b).via _ _ _ a iy ⟨k,r⟩ ⟨1,e⟩
      by_cases q : n=0
      · have u : k=0 := by omega
        subst k
        have := (shallow h b).unit.zero _ _ r
        subst y;exact ⟨1,e,by omega⟩
      have l := (shallow h b).cap _ _ a ⟨j,p⟩
      rw [uniqueToll h p] at l
      exact ⟨j,p,by omega⟩
    have u : (y=3 ∧ b=true ∧ z=6) ∨ (y=4 ∧ (z=0 ∨ (z=3 ∧ d=2))) := by
      unfold edge tiny at f;grind
    have l : 1≤k := by
      by_cases v : k=0
      · subst k
        have := (shallow h b).unit.zero _ _ r
        omega
      omega
    rcases u with ⟨rfl,rfl,rfl⟩|⟨rfl,rfl|⟨rfl,rfl⟩⟩
    · exact ⟨if x=0 then 2 else 1,by simp [tiny,a],by split <;> omega⟩
    · exact ⟨2,by unfold tiny at *;grind,by omega⟩
    exact ⟨toll 2 x,by simp [tiny,a],by unfold toll;split <;> omega⟩

theorem shortest (h : Small d) :
    tiny d b x c n ↔ x<d ∧ PathTo d b x c n ∧ ∀ k, PathTo d b x c k → n≤k := by
  constructor
  · intro t
    refine ⟨t.1,reaches h t,fun k r => ?_⟩
    obtain ⟨j,p,g⟩ := pathCost h t.1 r
    rw [← uniqueToll h t,uniqueToll h p];exact g
  rintro ⟨a,t,f⟩
  obtain ⟨k,p,g⟩ := pathCost h a t
  have e := Nat.le_antisymm g (f _ (reaches h p))
  rwa [← e]

#print axioms shortest

end Shallow
end Envelope
