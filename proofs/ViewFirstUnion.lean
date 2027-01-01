import ViewFirstDepth
namespace Cache
namespace ViewFirst
open ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

variable {p : View K E → List K}

def Possible (L A : List (Event X E) → Prop) (f : X → K)
    (w : List (Event X E)) (c : Cap K) :=
  ∃ n, Can L A f (fun _ => id) w c n

theorem uniform (a : L w) (h : First L f c (d+1))
    (r : Follows L (observe f (d+1)) f c p) :
    Possible L A f w c ↔ Follows (union L A) (labelAt L f w (d+1)) f c p := by
  constructor
  · intro v
    have t := (firstLaw a h).mp v
    exact (ViewReset.law (fun _ m => .inl m)
      (g₀:=id) (f:=f) (d:=d) (s:=observe f (d+1) [] w) ⟨w,a,rfl⟩).mpr
      ⟨r,(ViewInterval.necessary a t).2⟩
  exact fun v => ⟨_,_,v⟩

theorem positiveLaw (a : L w) (h : First L f c (d+1)) :
    Possible L A f w c ↔ Supported L A f (d+1) := by
  unfold Possible
  rw [firstLaw a h,ViewInterval.positive a,and_iff_right h.1]
  constructor
  · exact fun v q x t m => v q x t (.inr m)
  rintro v q x t (m|m) b
  · exact ⟨_,_,m,rfl⟩
  exact v q x t m b

theorem families {I : Type} {T : I → List (Event X E) → Prop}
    (a : L w) (h : First L f c (d+1)) :
    Possible L (fun y => ∃ i, T i y) f w c ↔ ∀ i, Possible L (T i) f w c := by
  simp only [positiveLaw a h]
  constructor
  · exact fun v i q x y m => v q x y ⟨i,m⟩
  rintro v q x y ⟨i,m⟩
  exact v i q x y m

theorem restrict {B : List (Event X E) → Prop} (h : ∀ t, B t → A t)
    (r : Possible L A f w c) : Possible L B f w c := by
  have u : ∀ t, union L B t → union L A t := fun t p => p.imp id (h t)
  obtain ⟨d,p,x,y,z⟩ := r
  exact ⟨d,p,fun t m => x _ (u _ m),fun q t m => y _ _ (u _ m),
    fun q e t m => z _ _ _ (u _ m)⟩

#print axioms uniform
#print axioms positiveLaw
#print axioms families
#print axioms restrict
end ViewFirst
end Cache
