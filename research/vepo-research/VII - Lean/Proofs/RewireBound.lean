import RewireLength
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}


theorem square (B : Nat) : pool B (B-1)=B*B := by
  cases B with
  | zero => rfl
  | succ n => simp only [pool,Nat.succ_sub_one];rw [Nat.mul_succ (n+1) n,Nat.add_comm]

theorem boundedBook (a : Box I E B) (b : Box I F B) (s : Marks I E=Marks I F) :
    Book I E (Marks I E) B (B-1) ∧ Book I F (Marks I E) B (B-1) := by
  have t (i j n) (m : Marks I E i j n) : n≤B-1 := by
    have := short a (boundedMark a m).2.1 m.2
    omega
  exact ⟨⟨a,fun _ _ _ => Iff.rfl,t⟩,⟨b,by rw [s];simp,t⟩⟩

theorem quadratic (a : Box I E B) (b : Box I F B) :
    Steps I (B*B) (fun G => DAG E ∧ DAG F → DAG G) E F (2*(B*B)) ↔
    Marks I E=Marks I F := by
  refine ⟨fun p => sameMarks (forget (uncount p)),fun h => ?_⟩
  obtain ⟨p,q⟩ := boundedBook a b h
  rw [← square B,Nat.two_mul]
  exact .join (countSpine p (fun _ u z => safe p u z.1))
    (turn (countSpine q (fun _ u z => safe q u z.2)))

#print axioms boundedBook
#print axioms quadratic
end Rewire
end Envelope
