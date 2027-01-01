import LinearSwitch
namespace Envelope
namespace Rewire
namespace Linear
variable {E F G D : Graph} {I P Q A C : Nat → Prop} {w : Word}
  {x y i j k d n a b c B t : Nat}

theorem initial (h : Match I E F B) : Path I E F B E (frame I E F B 0) := by
  have w : Sub (Layer E B I All) (stage I E F B (fun j => 0≤j) (fun j => j<0) 0) :=
    fun _ _ e => .inl (.inl (layerSub (fun _ a => a) (fun _ _ => Nat.zero_le _) _ _ e))
  have k : Keeps I E (Layer E B I All) :=
    fun _ _ _ m => route m.2.1 (boundedMark h.left m).1 trivial
  have p := climb h (fun _ m q => Nat.not_lt_of_ge m q) (fun _ _ => by omega) w k
  exact .join (duplicate h.left (Nat.le_refl B) (by omega) (fun d => d.1))
    (.join p (reverse (enter h 0 0)))

theorem finalPath (h : Match I E F B) : Path I E F B F (frame I E F B B) := by
  have w : Sub (Layer F (2*B) I All) (stage I E F B (fun j => B≤j) (fun j => j<B) 0) := by
    rintro x y ⟨i,j,e,p,q⟩
    exact .inl (.inr ⟨i,j,e,p,Or.imp id (fun u => ⟨u.1,(h.right.2 _ _ e).2⟩) q⟩)
  have k : Keeps I E (Layer F (2*B) I All) := by
    intro i j n m
    rw [h.marks] at m
    exact route m.2.1 (boundedMark h.right m).1 trivial
  have p := climb h (fun _ m q => Nat.not_lt_of_ge m q) (fun _ _ => by omega) w k
  exact .join (duplicate h.right (d:=2*B) (by omega) (by omega) (fun d => d.2))
    (.join p (reverse (enter h B 0)))

theorem linear (a : Box I E B) (b : Box I F B) :
    Toggles I (4*B) (fun J => DAG E ∧ DAG F → DAG J) E F ↔
      Marks I E=Marks I F := by
  refine ⟨fun p => sameMarks (forget (rowsOfEdges p)),fun s => ?_⟩
  have h : Match I E F B := ⟨a,b,s⟩
  have c : Closed (fun J => DAG E ∧ DAG F → DAG J) :=
    fun U V y o u v D g t => closedDAG U V y o (u t) (v t) D g
  exact (serialize c).mp (.join (initial h) (.join (transferAll h B) (reverse (finalPath h))))

theorem iffChain (a : Box I E B) (b : Box I F B) :
    Toggles I (4*B) (fun J => DAG E ∧ DAG F → DAG J) E F ↔ Chain I E F :=
  ⟨fun p => forget (rowsOfEdges p),fun p => (linear a b).mpr (sameMarks p)⟩

#print axioms linear
#print axioms iffChain
end Linear
end Rewire
end Envelope
