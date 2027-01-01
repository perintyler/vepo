import LinearSafe
namespace Envelope
namespace Rewire
namespace Linear
variable {E F G D : Graph} {I P Q A C : Nat → Prop} {w : Word}
  {x y i j k d n a b c B t : Nat}

theorem symm (h : Pure I (row I E) (row I F)) : Pure I (row I F) (row I E) :=
  fun _ o l i j => (h _ o l i j).symm

theorem trans (a : Pure I (row I E) (row I F)) (b : Pure I (row I F) (row I G)) :
    Pure I (row I E) (row I G) := fun _ o l i j => (a _ o l i j).trans (b _ o l i j)

theorem via (a : Sub E G) (b : Sub F G) (h : Box I G B)
    (p : Pure I (row I E) (row I G)) (q : Pure I (row I F) (row I G))
    {K : Prop} (g : K → DAG G) :
    Track I B (fun J => K → DAG J) E F := by
  have dag (D) (t : Sub D G) (v : K) : DAG D := fun _ _ r => g v _ _ (subset r t)
  exact .join (sweep a h fun _ u v => ⟨dag _ v,between u v p⟩)
    (reverse (sweep b h fun _ u v => ⟨dag _ v,between u v q⟩))

def decode (d x : Nat) := if x<d then x else x-d

theorem walk (h : Box I E B) (l : B≤d)
    (s : Route (union E (Layer E d I C)) i j n) :
    Route E (decode d i) (decode d j) n := by
  induction s with
  | self => exact .self _
  | @step x y z n e _ ih =>
    refine .step ?_ ih
    rcases e with t|⟨a,b,t,u,v⟩
    · obtain ⟨p,q⟩ := h.2 _ _ t
      simpa [decode,show x<d by omega,show y<d by omega] using t
    obtain ⟨p,q⟩ := h.2 _ _ t
    have f : decode d x=a := by unfold decode;rcases u with h|⟨h,_⟩ <;> split <;> omega
    have g : decode d y=b := by unfold decode;rcases v with h|⟨h,_⟩ <;> split <;> omega
    rwa [f,g]

abbrev All (_ : Nat) := True

theorem duplicate {K : Prop} (h : Box I E B) (l : B≤d) (u : d≤3*B) (g : K → DAG E) :
    Track I (4*B) (fun J => K → DAG J) E (Layer E d I All) := by
  let D := union E (Layer E d I All)
  have p : Pure I (row I E) (row I E) := fun _ _ _ _ _ => Iff.rfl
  have safe (G : Graph) (a : Sub G D) : Safe I E E G := by
    intro y
    refine ⟨decode d y,by unfold decode;split <;> omega,.inl ?_⟩
    intro x v n r
    have t := walk h l (subset r a)
    have z := h.1 x v
    simp [decode,show x<d by omega] at t
    exact ⟨n,t,Nat.le_refl _⟩
  have a : Pure I (row I E) (row I D) :=
    preserve p (safe D (fun _ _ t => t)) (fun _ _ _ m => subset m.2.1 (fun _ _ t => .inl t))
  have b : Pure I (row I E) (row I (Layer E d I All)) :=
    preserve p (safe _ (fun _ _ t => .inr t)) (fun _ _ _ m =>
      route m.2.1 (boundedMark h m).1 trivial)
  exact via (fun _ _ t => .inl t) (fun _ _ t => .inr t)
    (unionBox (Geometry.Fixed.Jump.enlarge h (by omega)) (layerBox h u))
    a (trans (symm b) a) (fun e _ _ r => g e _ _ (walk h l r))

#print axioms duplicate
end Linear
end Rewire
end Envelope
