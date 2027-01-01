import LinearClimb
namespace Envelope
namespace Rewire
namespace Linear
variable {E F G D : Graph} {I P Q A C : Nat → Prop} {w : Word}
  {x y i j k d n a b c B t : Nat}

def frame (I : Nat → Prop) (E F : Graph) (B n : Nat) :=
  core I E F B (fun j => n≤j) (fun j => j<n)

theorem enter (h : Match I E F B) (n t : Nat) :
    Path I E F B (frame I E F B n)
      (stage I E F B (fun j => n≤j) (fun j => j<n) t) :=
  climb h (fun _ m q => Nat.not_lt_of_ge m q)
    (fun j _ => by omega) (fun _ _ e => .inl e)
    (keepCore h (fun j _ => by omega))

theorem change (h : Match I E F B) (n : Nat) :
    Path I E F B (frame I E F B n) (frame I E F B (n+1)) := by
  let D := stage I E F B (fun j => n<j) (fun j => j<n) n
  have keep : Keeps I E D := keepStage h (fun j _ => by omega)
  have a : Sub D (stage I E F B (fun j => n≤j) (fun j => j<n) n) := by
    rintro x y ((p|q)|r)
    · exact .inl (.inl (layerSub (fun _ u => u) (fun _ u => Nat.le_of_lt u) _ _ p))
    · exact .inl (.inr q)
    exact .inr r
  have b : Sub D (stage I E F B (fun j => n+1≤j) (fun j => j<n+1) n) := by
    rintro x y ((p|q)|r)
    · exact .inl (.inl p)
    · exact .inl (.inr (layerSub (fun _ u => u) (fun _ u => Nat.lt_succ_of_lt u) _ _ q))
    exact .inr r
  have u := climb h (fun _ m q => Nat.not_lt_of_ge m q)
    (fun j _ => by omega) a keep
  have v := climb h (fun _ m q => Nat.not_lt_of_ge m q)
    (fun j _ => by omega) b keep
  exact .join (enter h n n) (.join (reverse u) (.join v (reverse (enter h (n+1) n))))

theorem transferAll (h : Match I E F B) (n : Nat) :
    Path I E F B (frame I E F B 0) (frame I E F B n) := by
  induction n with
  | zero => exact .join (enter h 0 0) (reverse (enter h 0 0))
  | succ n ih => exact .join ih (change h n)

#print axioms transferAll
end Linear
end Rewire
end Envelope
